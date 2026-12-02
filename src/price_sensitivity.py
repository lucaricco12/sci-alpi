"""Reproduce SQ3 and test documented choices using saved data only.

Outputs are additional checks, not silent replacements of presentation results.
All scaling, choice of k, cluster fitting and regression fitting happen inside
each training fold for the new cross-validation. Snow risk is never included.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import silhouette_score
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler
import statsmodels.api as sm
from threadpoolctl import threadpool_limits

from snow_validation import project_root

FEATURES = ("elevation_top_m", "vertical_drop_m", "rating_stars", "slope_km", "lifts_count", "hotels_4_5_star_10km")
SEED = 42
MODELS = ("M0", "M1", "M2", "M3")
NAMES = {"M0": "Mean-log-relative-price baseline", "M1": "Country",
         "M2": "Group + base elevation + distance", "M3": "M2 + country"}


@dataclass
class Groups:
    scaler: StandardScaler
    estimator: KMeans
    label_rank: dict
    k: int
    silhouette: float
    candidates: list


def fit_groups(frame, ks=range(2, 7), min_group=15):
    x = frame.loc[:, FEATURES].to_numpy(float)
    if not np.isfinite(x).all():
        raise ValueError("Clustering requires finite measured features; missing is not zero.")
    scaler = StandardScaler().fit(x)
    z = scaler.transform(x)
    candidates = []
    fitted = {}
    for k in ks:
        if k >= len(frame):
            continue
        km = KMeans(n_clusters=k, n_init=50, random_state=SEED).fit(z)
        sizes = np.bincount(km.labels_, minlength=k)
        score = float(silhouette_score(z, km.labels_))
        candidates.append({"k": int(k), "silhouette": score, "smallest_group": int(sizes.min())})
        fitted[k] = km
    eligible = [c for c in candidates if c["smallest_group"] >= min_group]
    if not eligible:
        raise ValueError("No eligible grouping; do not manufacture a tiny group.")
    chosen = max(eligible, key=lambda row: row["silhouette"])
    km = fitted[chosen["k"]]
    order = pd.Series(z.mean(axis=1)).groupby(km.labels_).mean().sort_values().index
    return Groups(scaler, km, {int(old): i+1 for i, old in enumerate(order)}, chosen["k"], chosen["silhouette"], candidates)


def group_labels(groups, frame):
    labels = groups.estimator.predict(groups.scaler.transform(frame.loc[:, FEATURES].to_numpy(float)))
    return np.array([groups.label_rank[int(x)] for x in labels])


def design(frame, labels, k, model):
    x = pd.DataFrame(index=frame.index)
    if model in {"M2", "M3"}:
        for c in range(2, k+1):
            x[f"group_{c}"] = (np.asarray(labels) == c).astype(float)
        x["base_elev_100m"] = frame.elevation_base_m / 100
        x["log_dist_nearest_city"] = np.log(frame.dist_nearest_city_km)
    if model in {"M1", "M3"}:
        for c in ("AT", "FR", "IT"):
            x[f"country_{c}"] = frame.country.eq(c).astype(float)
    if model not in MODELS:
        raise ValueError("Unknown price model.")
    return x


def prepare_sample(features, country_stats):
    if not features.resort_id.is_unique:
        raise ValueError("Resort IDs must be unique before price modelling.")
    df = features.loc[features.in_alpine_analysis_set].copy()
    if not df.hotels_status.eq("openstreetmap_overpass").all():
        raise ValueError("The six-feature comparison requires measured hotel counts.")
    df["vertical_drop_m"] = df.elevation_top_m - df.elevation_base_m
    df.loc[~df.slope_status.eq("reparsed"), "slope_km"] = np.nan
    missing = df.loc[df[list(FEATURES)].isna().any(axis=1), "resort_id"].tolist()
    df = df.dropna(subset=list(FEATURES)).copy().reset_index(drop=True)
    pli = country_stats.loc[country_stats.year.eq(2024), ["country", "pli_eu27"]]
    if not pli.country.is_unique:
        raise ValueError("A single 2024 PLI value per country is required.")
    df["pli_2024"] = df.country.map(pli.set_index("country").pli_eu27)
    needed = ["price_day_eur", "pli_2024", "dist_nearest_city_km", "elevation_base_m"]
    if not np.isfinite(df[needed].to_numpy(float)).all() or (df[needed] <= 0).any().any():
        raise ValueError("Prices, PLI, distances and base elevations must be finite and positive.")
    return df, missing


def add_outcome(frame):
    df = frame.copy().reset_index(drop=True)
    df["price_relative"] = df.price_day_eur / (df.pli_2024 / 100)
    df["y"] = np.log(df.price_relative)
    return df


def cross_validate(frame, n_splits=5):
    """Hold-out features never enter the fitted scaler or clustering decision."""
    records, folds = [], []
    for fold, (train_idx, test_idx) in enumerate(KFold(n_splits=n_splits, shuffle=True, random_state=SEED).split(frame), 1):
        train, test = frame.iloc[train_idx], frame.iloc[test_idx]
        groups = fit_groups(train)
        train_labels, test_labels = group_labels(groups, train), group_labels(groups, test)
        folds.append({"fold": fold, "n_train": len(train), "n_test": len(test), "selected_k": groups.k,
            "training_silhouette": groups.silhouette,
            "training_feature_means": json.dumps(groups.scaler.mean_.tolist()),
            "training_resort_ids_sha256": hashlib.sha256("\n".join(train.resort_id).encode()).hexdigest()})
        for model in MODELS:
            x_train = design(train, train_labels, groups.k, model)
            x_test = design(test, test_labels, groups.k, model)
            if model == "M0":
                predicted_log = np.full(len(test), train.y.mean())
            else:
                fitted = LinearRegression().fit(x_train, train.y)
                predicted_log = fitted.predict(x_test)
            predicted_eur = np.exp(predicted_log) * test.pli_2024.to_numpy() / 100
            for pos, (_, row) in enumerate(test.iterrows()):
                records.append({"resort_id": row.resort_id, "fold": fold, "model": model,
                    "actual_eur": float(row.price_day_eur), "predicted_eur": float(predicted_eur[pos]),
                    "actual_log_relative": float(row.y), "predicted_log_relative": float(predicted_log[pos])})
    predictions = pd.DataFrame(records)
    if predictions.duplicated(["resort_id", "model"]).any() or len(predictions) != len(frame)*len(MODELS):
        raise ValueError("Every resort must have exactly one held-out prediction per model.")
    return predictions, pd.DataFrame(folds)


def country_anova(frame):
    by_country = [g.price_day_eur.to_numpy() for _, g in frame.groupby("country")]
    f, p = stats.f_oneway(*by_country)
    mean = frame.price_day_eur.mean()
    between = sum(len(g)*(g.mean()-mean)**2 for g in by_country)
    total = ((frame.price_day_eur-mean)**2).sum()
    return float(f), float(p), float(between/total)


def evaluate_scenario(frame, name):
    df = add_outcome(frame)
    groups = fit_groups(df)
    labels = group_labels(groups, df)
    predictions, folds = cross_validate(df)
    summary, coefficients = [], []
    for model in MODELS:
        x = design(df, labels, groups.k, model)
        x_const = sm.add_constant(x, has_constant="add") if x.shape[1] else pd.DataFrame({"const": np.ones(len(df))})
        fit = sm.OLS(df.y, x_const).fit(cov_type="HC3")
        ci = fit.conf_int()
        for term in fit.params.index:
            coefficients.append({"scenario": name, "model": model, "term": term, "coef_log": fit.params[term],
                "robust_se_HC3": fit.bse[term], "p_value": fit.pvalues[term],
                "effect_pct": 100*np.expm1(fit.params[term]) if term != "const" else np.nan,
                "effect_pct_ci_low": 100*np.expm1(ci.loc[term, 0]) if term != "const" else np.nan,
                "effect_pct_ci_high": 100*np.expm1(ci.loc[term, 1]) if term != "const" else np.nan})
        pred = predictions[predictions.model.eq(model)]
        group_term = f"group_{groups.k}"
        summary.append({"scenario": name, "model": model, "specification": NAMES[model], "n_areas": len(df),
            "selected_k_full_fit": groups.k, "silhouette_full_fit": groups.silhouette,
            "r_squared_log_relative_in_sample": float(fit.rsquared),
            "rmse_eur_5fold_training_only_pipeline": float(np.sqrt(np.mean((pred.actual_eur-pred.predicted_eur)**2))),
            "rmse_log_5fold_training_only_pipeline": float(np.sqrt(np.mean((pred.actual_log_relative-pred.predicted_log_relative)**2))),
            "highest_group_effect_pct": 100*np.expm1(fit.params[group_term]) if group_term in fit.params else np.nan})
    for table in (predictions, folds):table.insert(0, "scenario", name)
    return pd.DataFrame(summary), pd.DataFrame(coefficients), predictions, folds


def make_scenarios(sample, verification, fx, map_review_ids=None):
    mismatch = set(verification.loc[~verification.country_match, "resort_id"])
    border = sample.cross_border | sample.resort_id.isin(mismatch)
    manual_prices = ~sample.price_source.eq("scraped")
    map_review = sample.coordinate_check.eq("access_point_within_7km_review") | sample.coordinate_method.eq("manual_correction_approximate")
    if map_review_ids is not None:
        map_review |= sample.resort_id.isin(map_review_ids)
    dates = pd.to_datetime(fx.date, errors="raise")
    rates = fx.loc[dates.dt.year.eq(2025)].copy()
    if rates.empty or not np.isfinite(rates.eur_chf).all() or (rates.eur_chf <= 0).any():
        raise ValueError("Positive saved 2025 daily FX observations are required.")
    factor = float(1/rates.eur_chf.mean())
    alternate = sample.copy()
    chf = alternate.currency.eq("CHF")
    if alternate.loc[chf, "price_day_raw"].isna().any():
        raise ValueError("The FX check needs the original Swiss prices, not reverse imputation.")
    alternate.loc[chf, "price_day_eur"] = alternate.loc[chf, "price_day_raw"] * factor
    scenarios = {
        "current_sample": sample,
        "without_border_or_country_mismatch": sample.loc[~border],
        "available_2025_average_fx": alternate,
        "without_manual_prices": sample.loc[~manual_prices],
        "without_flagged_map_positions": sample.loc[~map_review],
        "combined_exclusions": sample.loc[~(border | manual_prices | map_review)],
    }
    meta = {"working_eur_per_chf": 1.05, "alternative_eur_per_chf": factor,
            "alternative_definition": "Reciprocal of mean CHF per EUR in available calendar-2025 daily observations",
            "n_fx_observations": len(rates), "fx_first_date": rates.date.min(), "fx_last_date": rates.date.max(),
            "border_or_country_mismatch_ids": sorted(sample.loc[border, "resort_id"]),
            "manual_price_ids": sorted(sample.loc[manual_prices, "resort_id"]),
            "map_review_position_ids": sorted(sample.loc[map_review, "resort_id"])}
    return scenarios, meta


def run_checks(root):
    root = Path(root)
    out = root / "data/processed"
    features = pd.read_csv(out / "resorts_features.csv")
    sample, missing = prepare_sample(features, pd.read_csv(out / "country_stats.csv"))
    review_file = root / "data/config/resort_location_review_20261202.csv"
    review_ids = pd.read_csv(review_file).resort_id if review_file.exists() else None
    scenarios, meta = make_scenarios(sample, pd.read_csv(out / "resort_coordinate_verification.csv"), pd.read_csv(out / "fx_eur_chf_daily.csv"), review_ids)
    rows, coefs, predictions, folds, anovas = [], [], [], [], []
    with threadpool_limits(limits=1):
        for name, frame in scenarios.items():
            print(f"Price sensitivity: {name}, {len(frame)} complete areas", flush=True)
            result = evaluate_scenario(frame, name)
            for output, part in zip((rows, coefs, predictions, folds), result):output.append(part)
            f, p, eta = country_anova(frame)
            anovas.append({"scenario": name, "n_areas": len(frame), "f_statistic": f, "p_value": p, "eta_squared_raw_eur": eta})
    summary, coefficients, prediction_table, fold_table = map(pd.concat, (rows, coefs, predictions, folds))
    summary.to_csv(out / "price_sensitivity_models.csv", index=False)
    coefficients.to_csv(out / "price_sensitivity_coefficients.csv", index=False)
    prediction_table.to_csv(out / "price_sensitivity_heldout_predictions.csv", index=False)
    fold_table.to_csv(out / "price_sensitivity_fold_audit.csv", index=False)
    pd.DataFrame(anovas).to_csv(out / "price_sensitivity_country_anova.csv", index=False)
    # Reproduce the plotted country comparison on all selected price rows, not 268 complete feature cases.
    f, p, eta = country_anova(features.loc[features.in_alpine_analysis_set])
    meta.update({"scope": "Additional sensitivity checks; operational sample and group decisions unchanged",
        "n_analysis_prices": int(features.in_alpine_analysis_set.sum()), "n_complete_model_cases": len(sample), "missing_feature_ids": missing,
        "all_price_rows_country_anova": {"f_statistic": f, "p_value": p, "eta_squared": eta},
        "features": list(FEATURES), "cv_seed": SEED, "cv_folds": 5, "cluster_starts": 50,
        "cv_preprocessing": "Scaler, k selection (2-6; smallest group >=15), clusters and regression fitted within each training fold",
        "snow_risk_included": False,
        "limitations": ["No validated climate-risk input", "One price season; associations only", "National PLI held as an external covariate",
            "No smearing correction: exponentiated log predictions are not guaranteed arithmetic mean euro prices",
            "Groups are refitted for each scenario; their composition may change", "Random-fold validation does not establish geographic or future-season generalisation"]})
    (out / "price_sensitivity_status.json").write_text(json.dumps(meta, indent=2) + "\n")
    figure(root, summary)
    return summary, meta


def figure(root, summary):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5))
    labels = ["Current sample", "No border cases", "2025 FX", "No manual prices", "No flagged map points", "Combined exclusions"]
    order = summary.scenario.drop_duplicates().tolist()
    y = np.arange(len(order))
    for model, color, offset in [("M2", "#0072b2", -.12), ("M3", "#d55e00", .12)]:
        s = summary[summary.model.eq(model)].set_index("scenario").loc[order]
        axes[0].scatter(s.highest_group_effect_pct, y+offset, label=model, color=color)
        axes[1].scatter(s.rmse_eur_5fold_training_only_pipeline, y+offset, label=model, color=color)
    for ax in axes:
        ax.set_yticks(y, labels); ax.invert_yaxis(); ax.grid(axis="x", alpha=.2)
        ax.spines[["top", "right"]].set_visible(False); ax.legend(frameon=False)
    axes[0].set_xlabel("Highest vs lowest group: adjusted association (%)")
    axes[1].set_xlabel("Training-only pipeline, 5-fold RMSE (EUR)")
    fig.suptitle("Price sensitivity: M2 group/elevation/distance; M3 also includes country", fontsize=12)
    fig.tight_layout()
    fig.savefig(Path(root) / "docs/figures/price_sensitivity_checks.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    run_checks(project_root(Path(__file__).resolve().parent))
