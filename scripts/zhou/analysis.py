"""Reproducible aggregate checks. No IBM output is generated here."""

import itertools
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.oneway import anova_oneway
from statsmodels.multivariate.factor_rotation import rotate_factors
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
from variables import items, scales, predictors as pred, mappings

SEED = 20261204


def save(folder, name, records, index=False):
    pd.DataFrame(records).to_csv(
        folder / (name + ".csv"), index=index, lineterminator="\n", float_format="%.12g"
    )


def alpha(x):
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var().sum() / x.sum(axis=1).var())


def factor(x, t):
    R = x.corr().to_numpy()
    n, k = x.shape
    ri = np.linalg.inv(R)
    partial = -ri / np.sqrt(np.outer(np.diag(ri), np.diag(ri)))
    np.fill_diagonal(partial, 0)
    off = R - np.eye(k)
    kmo = np.sum(off**2) / (np.sum(off**2) + np.sum(partial**2))
    bart = -(n - 1 - (2 * k + 5) / 6) * np.linalg.slogdet(R)[1]
    rng = np.random.default_rng(SEED)
    rand = np.array(
        [
            np.linalg.eigvalsh(np.corrcoef(rng.standard_normal((n, k)), rowvar=False))[::-1]
            for _ in range(1000)
        ]
    )
    obs = np.linalg.eigvalsh(R)[::-1]
    crit = np.quantile(rand, 0.95, axis=0)
    save(t, "parallel_analysis", dict(observed=obs, random95=crit))
    # Principal axis factoring: iterated squared multiple correlation estimates.
    h = 1 - 1 / np.diag(ri)
    for it in range(100):
        mat = R.copy()
        np.fill_diagonal(mat, h)
        vals, vecs = np.linalg.eigh(mat)
        load = vecs[:, ::-1][:, :2] * np.sqrt(vals[::-1][:2])
        h_new = (load**2).sum(axis=1)
        if max(abs(h_new - h)) < 1e-7:
            break
        h = h_new
    else:
        raise ArithmeticError("PAF did not converge")
    norm = np.sqrt(h_new)[:, None]
    pattern, trans = rotate_factors(load / norm, "oblimin", 0, "oblique", max_tries=1000, tol=1e-7)
    pattern *= norm
    # Orient for presentation only. Column signs are arbitrary.
    signs = np.sign(pattern[np.argmax(np.abs(pattern), axis=0), np.arange(2)])
    pattern *= signs
    phi = (trans.T @ trans) * np.outer(signs, signs)
    if not np.allclose(np.diag(pattern @ phi @ pattern.T), h_new, atol=1e-5):
        raise ArithmeticError("Rotation check failed")
    save(
        t,
        "factor_loadings",
        dict(item=items, factor1=pattern[:, 0], factor2=pattern[:, 1], communality=h_new),
    )
    save(t, "communalities", dict(item=items, initial=1 - 1 / np.diag(ri), extraction=h_new))
    return dict(
        kmo=float(kmo),
        bartlett_chi2=float(bart),
        bartlett_df=k * (k - 1) // 2,
        factor_corr=float(phi[0, 1]),
        paf_iterations=it + 1,
    )


def models(d, t):
    reg = []
    diag = []
    for name, sub in [("all", d), ("unflagged", d[d.flag70 == 0])]:
        for variant, predictors in [("raw", pred), ("reverse", pred[:-1] + ["pr_rev"])]:
            key = name + "_" + variant
            x = sm.add_constant(sub[predictors])
            y = sub.ui
            m = sm.OLS(y, x).fit()
            if not np.allclose(np.linalg.lstsq(x, y, rcond=None)[0], m.params):
                raise ArithmeticError("OLS mismatch")
            hc = m.get_robustcov_results(cov_type="HC3", use_t=True)
            ci = hc.conf_int()
            cooks = m.get_influence().cooks_distance[0]
            diag.append(
                dict(
                    model=key,
                    n=len(sub),
                    r2=m.rsquared,
                    adj_r2=m.rsquared_adj,
                    F=m.fvalue,
                    p_F=m.f_pvalue,
                    BP_LM_p=het_breuschpagan(m.resid, x)[1],
                    RESET_HC3_F_p=float(
                        linear_reset(m, power=2, use_f=True, cov_type="HC3").pvalue
                    ),
                    Shapiro_residual_p=stats.shapiro(m.resid).pvalue,
                    max_cook=float(cooks.max()),
                    cook_gt_4_n=int((cooks > 4 / len(sub)).sum()),
                    fitted_below1_above5=int(((m.fittedvalues < 1) | (m.fittedvalues > 5)).sum()),
                )
            )
            vif = np.diag(np.linalg.inv(sub[predictors].corr()))
            for j, v in enumerate(x.columns):
                reg.append(
                    dict(
                        model=key,
                        n=len(sub),
                        variable=v,
                        B=m.params[v],
                        SE_OLS=m.bse[v],
                        p_OLS=m.pvalues[v],
                        SE_HC3=hc.bse[j],
                        p_HC3_t=hc.pvalues[j],
                        CI_low=ci[j, 0],
                        CI_high=ci[j, 1],
                        VIF=vif[j - 1] if j else None,
                    )
                )
    save(t, "regression_recheck", reg)
    save(t, "regression_diagnostics", diag)
    return diag


def compare(d, t):
    alltests = []
    pairs = []
    descriptives = []
    for label, sub in [("all", d), ("unflagged", d[d.flag70 == 0])]:
        tests = []
        for g in ["gender", "age2", "care2", "educ", "income", "living"]:
            groups = {i: v.ui.to_numpy() for i, v in sub.groupby(g)}
            a = list(groups.values())
            for j, v in groups.items():
                descriptives.append(
                    dict(
                        sample=label,
                        group=g,
                        code=j,
                        n=len(v),
                        mean=v.mean(),
                        sd=v.std(ddof=1),
                        shapiro_p=stats.shapiro(v).pvalue,
                    )
                )
            row = dict(
                sample=label,
                variable=g,
                n=len(sub),
                min_group_n=min(map(len, a)),
                levene_mean_p=stats.levene(*a, center="mean").pvalue,
            )
            if len(a) == 2:
                q = stats.ttest_ind(*a, equal_var=False)
                lo, hi = q.confidence_interval()
                diff = a[0].mean() - a[1].mean()
                pooled = np.sqrt(sum((len(v) - 1) * v.var(ddof=1) for v in a) / (len(sub) - 2))
                row.update(
                    stat=q.statistic,
                    df1=q.df,
                    df2=None,
                    p=q.pvalue,
                    delta=diff,
                    ci_lo=lo,
                    ci_hi=hi,
                    cohen_d=diff / pooled,
                )
            else:
                q = anova_oneway(a, use_var="unequal")
                row.update(stat=q.statistic, df1=q.df[0], df2=q.df[1], p=q.pvalue)
            rank = (
                stats.mannwhitneyu(*a, method="asymptotic", use_continuity=False)
                if len(a) == 2
                else stats.kruskal(*a)
            )
            row.update(rank_stat=rank.statistic, rank_p=rank.pvalue)
            tests.append(row)
            if g == "living" and label == "all":
                for (j, u), (k, v) in itertools.combinations(groups.items(), 2):
                    w = stats.ttest_ind(u, v, equal_var=False)
                    gh = stats.studentized_range.sf(abs(w.statistic) * np.sqrt(2), len(a), w.df)
                    pairs.append(
                        dict(group1=j, group2=k, difference=u.mean() - v.mean(), p_gh=gh, df=w.df)
                    )
        for row, adj in zip(tests, multipletests([r["p"] for r in tests], method="holm")[1]):
            row["p_holm"] = adj
        for row, adj in zip(tests, multipletests([r["rank_p"] for r in tests], method="holm")[1]):
            row["rank_holm"] = adj
        alltests.extend(tests)
    save(t, "group_sensitivity", alltests)
    save(t, "group_descriptives", descriptives)
    save(t, "posthoc", pairs)
    save(t, "welch_t", alltests[:3])
    save(t, "welch_anova", alltests[3:6])


def clusters(d, t):
    z = StandardScaler().fit_transform(d[pred])
    fits = [KMeans(n_clusters=k, n_init=50, random_state=SEED).fit(z) for k in range(2, 7)]
    sil = [silhouette_score(z, f.labels_) for f in fits]
    save(t, "cluster_selection", dict(k=range(2, 7), silhouette=sil))
    km = fits[0]
    rng = np.random.default_rng(SEED)
    ari = []
    for i in range(50):
        ix = rng.choice(len(d), 160, replace=False)
        zz = StandardScaler().fit_transform(d.iloc[ix][pred])
        f = KMeans(n_clusters=2, n_init=20, random_state=i).fit(zz)
        ari.append(adjusted_rand_score(km.labels_[ix], f.labels_))
    profiles = d[pred + ["ui"]].groupby(km.labels_).mean()
    profiles["n"] = np.bincount(km.labels_)
    profiles = profiles.sort_values("n", ascending=False)
    profiles.insert(0, "cluster", [1, 2])
    save(t, "cluster_profiles", profiles)
    return dict(
        cluster_ari_median=float(np.median(ari)),
        cluster_ari_p10=float(np.quantile(ari, 0.1)),
        cluster_ari_min=float(min(ari)),
        cluster_silhouette=float(sil[0]),
    )


def analyse(d, t):
    data = d[items]
    six = d[list(scales)]
    save(t, "descriptives", six.agg(["count", "mean", "std", "min", "max", "median"]).T, True)
    save(t, "reliability", [dict(scale=k, alpha=alpha(d[v])) for k, v in scales.items()])
    save(
        t,
        "demographics",
        [
            dict(variable=k, code=i, n=int(v), share=v / len(d))
            for k in mappings
            for i, v in d[k].value_counts().sort_index().items()
        ],
    )
    rho, p = stats.spearmanr(six)
    for name, mat in [("spearman_rho", rho), ("spearman_p", p)]:
        save(t, name, pd.DataFrame(mat, index=six.columns, columns=six.columns), True)
    ui_freq = d.ui.value_counts().sort_index()
    save(t, "ui_counts", dict(score=ui_freq.index, n=ui_freq.values, share=ui_freq.values / len(d)))
    # Separate buying and sharing when the same mean represents different answers.
    pairs = pd.crosstab(d.UI1, d.UI2).reindex(index=range(1, 6), columns=range(1, 6), fill_value=0)
    pairs.columns = [f"UI2_{i}" for i in pairs.columns]
    save(t, "intention_pairs", pairs, True)
    compare(d, t)
    return dict(
        n=len(d),
        response_rows=int(data.size),
        raw_item_alpha=alpha(data),
        reverse_item_alpha=alpha(data.assign(PR1=6 - data.PR1, PR2=6 - data.PR2)),
        flag70=int(d.flag70.sum()),
        all_same=int((d.maxsame == 13).sum()),
        original_variables_including_id=21,
        derived_variables=11,
        diagnostics=models(d, t),
        **factor(data, t),
        **clusters(d, t)
    )
