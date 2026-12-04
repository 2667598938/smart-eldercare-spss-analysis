from pathlib import Path
import sys, hashlib, json
import numpy as np,pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.oneway import anova_oneway
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score,adjusted_rand_score
P=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else P/'source.csv'
source=pd.read_csv(src); cov=['gender','age','education','income','self_care','living_condition','experience']; cov=['cov_'+c for c in cov]
items='PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2'.split()
assert source.shape==(2600,10) and not source.isna().any().any()
assert not source.duplicated(['id','item']).any() and set(source.item)==set(items) and source.resp.isin(range(1,6)).all()
assert source.groupby('id').size().eq(13).all() and source.groupby('id')[cov].nunique().eq(1).all().all()
assert source.id.nunique()==200
assert source.id.map(lambda x:int(x)==x).all()
demo=source[['id']+cov].drop_duplicates('id').set_index('id').sort_index(); data=source.pivot(index='id',columns='item',values='resp')[items].sort_index(); assert demo.index.equals(data.index)
# Explicit stable codes; do not repair ambiguous original income boundaries.
mappings={
'gender':('性别','nominal', [('Male','男'),('Female','女')]),
'agegrp':('年龄组','ordinal',[('60 ~ 74 years old','60–74岁'),('75 ~ 90 years old','75–90岁'),('＞ 90 years old','90岁以上')]),
'educ':('学历','ordinal',[('Illiterate','未接受正规教育'),('Primary School','小学'),('Junior High School','初中'),('High School and above','高中及以上')]),
'income':('月收入类别（保留来源边界）','ordinal',[('＜ 1000 yuan','低于1000元'),('1000 ~ 2000 yuan','1000–2000元'),('2001 ~ 3000 yuan','2001–3000元'),('＞ 3001 yuan','高于3001元（原标签）')]),
'care':('自理能力','ordinal',[('Fully independent','完全自理'),('Need some help','需要部分帮助'),('Fully dependent','完全依赖')]),
'living':('居住方式','nominal',[('Individuals living alone','独居'),('Living with spouse only','仅与配偶居住'),('Living with children only','仅与子女居住'),('Living with spouse and children','与配偶及子女居住')]),
'exper':('智能家居了解程度（原始类别）','nominal',[('No knowledge','不了解'),('Understanding','了解'),('Familiar','熟悉'),('Mastery','掌握'),('Proficient','熟练')])}
# Last variable nominal because published ordering / translation not independently established.
labels=dict(zip(items,['智能家居是生活必需系统','智能家居更能满足需要','智能家居改善生活质量','智能家居容易学习操作','智能家居生活便利','未来主动购买智能家居产品','愿向亲友分享智能家居产品','子女会指导使用','子女指导下容易操作','购买和使用费用可接受','智能家居物有所值','相信智能家居安全稳定（原始编码）','相信智能家居不会泄露隐私（原始编码）']))
scales={'pu':items[:3],'peou':items[3:5],'ui':items[5:7],'its':items[7:9],'pv':items[9:11],'pr':items[11:]}
scale_names=dict(zip(scales,['感知有用性','感知易用性','使用意愿','代际技术支持','感知价值','PR原始方向得分']))
coded=pd.DataFrame(index=demo.index); dictionary=[['id','受访者编号','numeric','nominal','原始ID','原始编号，非分析预测变量']]
for (name,(label,measure,levels)),col in zip(mappings.items(),cov):
 assert set(demo[col])==set(x[0] for x in levels),(col,set(demo[col]))
 coded[name]=demo[col].map({en:i+1 for i,(en,cn) in enumerate(levels)}).astype(int)
 dictionary.append([name,label,'numeric',measure,'; '.join(f'{i+1}={cn} [{en}]' for i,(en,cn) in enumerate(levels)),'来源原始类别，不推断未调查的连续数值'])
for v in items:dictionary.append([v,labels[v],'numeric','ordinal','1=完全不同意;2=不同意;3=中立;4=同意;5=完全同意','PR1/PR2原始值不改变；方向待原工作簿核实' if v.startswith('PR') else '保留原始响应'])
D=coded.join(data,validate='one_to_one'); assert D.shape==(200,20)
for k,v in scales.items():D[k]=D[v].mean(axis=1);dictionary.append([k,scale_names[k],'numeric','scale','1–5','算术均值：'+','.join(v)])
D['pr_rev']=6-D.pr;D['age2']=(D.agegrp>=2).astype(int);D['care2']=(D.care>=2).astype(int);D['maxsame']=data.apply(lambda r:r.value_counts().max(),axis=1);D['flag70']=(D.maxsame>=10).astype(int)
for name,label,measure,values,rule in [('pr_rev','PR方向翻转敏感性得分','scale','1–5','6-pr；不是另一个独立构念'),('age2','合并年龄组','nominal','0=60–74岁;1=75岁及以上','合并极小年龄组'),('care2','合并自理能力组','nominal','0=完全自理;1=需要帮助或依赖','合并极小自理组'),('maxsame','13题中出现次数最多的选项频数','scale','1–13','仅作为质量诊断'),('flag70','相同选项占比达到70%','nominal','0=未达到;1=达到','maxsame>=10；主分析不删')]:dictionary.append([name,label,'numeric',measure,values,rule])
coded.to_csv(P/'demographics_numeric.csv',encoding='utf-8');data.to_csv(P/'items_numeric.csv',encoding='utf-8');D.to_csv(P/'analysis_numeric.csv',encoding='utf-8-sig');pd.DataFrame(dictionary,columns=['variable','label','type','measure','value_labels','rule']).to_csv(P/'variable_dictionary.csv',index=False,encoding='utf-8-sig')
# Independent recheck OLS with lstsq and explicit KMO; then compare model alternatives.
pred=['pu','peou','its','pv','pr']; X=sm.add_constant(D[pred]); y=D.ui; b=np.linalg.lstsq(X,y,rcond=None)[0]; model=sm.OLS(y,X).fit(); assert np.allclose(b,model.params)
R=data.corr().to_numpy();Ri=np.linalg.inv(R);pc=-Ri/np.sqrt(np.outer(np.diag(Ri),np.diag(Ri)));np.fill_diagonal(pc,0);off=R-np.eye(13);kmo=float(np.sum(off**2)/(np.sum(off**2)+np.sum(pc**2)));bart=float(-(len(D)-1-(2*13+5)/6)*np.linalg.slogdet(R)[1]);
def alpha(x):return x.shape[1]/(x.shape[1]-1)*(1-x.var().sum()/x.sum(axis=1).var())
reg=[]; diag=[]
for name,subset,predictors in [('all_raw',D,pred),('unflagged_raw',D[D.flag70==0],pred),('all_reverse',D,pred[:-1]+['pr_rev']),('unflagged_reverse',D[D.flag70==0],pred[:-1]+['pr_rev'])]:
 xx=sm.add_constant(subset[predictors]); m=sm.OLS(subset.ui,xx).fit(); hc=m.get_robustcov_results(cov_type='HC3',use_t=True); ci=hc.conf_int(); infl=m.get_influence(); bp=het_breuschpagan(m.resid,xx); reset=linear_reset(m,power=2,use_f=True,cov_type='HC3');diag.append({'model':name,'n':len(subset),'r2':m.rsquared,'adj_r2':m.rsquared_adj,'BP_LM_p':bp[1],'RESET_HC3_F_p':float(reset.pvalue),'Shapiro_residual_p':stats.shapiro(m.resid).pvalue,'max_cook':float(infl.cooks_distance[0].max()),'cook_gt_4_n':int((infl.cooks_distance[0]>4/len(subset)).sum()),'fitted_below1_above5':int(((m.fittedvalues<1)|(m.fittedvalues>5)).sum())})
 for j,v in enumerate(xx.columns):reg.append({'model':name,'n':len(subset),'variable':v,'B':m.params[v],'SE_OLS':m.bse[v],'p_OLS':m.pvalues[v],'SE_HC3':hc.bse[j],'p_HC3_t':hc.pvalues[j],'CI_low':ci[j,0],'CI_high':ci[j,1]})
pd.DataFrame(reg).to_csv(P/'regression_recheck.csv',index=False);pd.DataFrame(diag).to_csv(P/'regression_diagnostics.csv',index=False)
# group significance & Holm in both sensitivity sets.
gtests=[]
for name,sub in [('all',D),('unflagged',D[D.flag70==0])]:
 rows=[]
 for g in ['gender','age2','care2','educ','income','living']:
  groups=[v.ui.to_numpy() for _,v in sub.groupby(g)]; assert min(map(len,groups))>=2
  if len(groups)==2:
   t=stats.ttest_ind(*groups,equal_var=False); row={'stat':t.statistic,'df1':t.df,'df2':np.nan,'p':t.pvalue}
  else:
   t=anova_oneway(groups,use_var='unequal'); row={'stat':t.statistic,'df1':t.df[0],'df2':t.df[1],'p':t.pvalue}
  rows.append({'sample':name,'variable':g,'n':len(sub),'min_group_n':min(map(len,groups)),**row})
 for row,adj in zip(rows,multipletests([x['p'] for x in rows],method='holm')[1]):row['p_holm']=adj
 gtests+=rows
pd.DataFrame(gtests).to_csv(P/'group_sensitivity.csv',index=False)
# 50 subsamples, cluster stability on overlapping observed rows; no significance claim.
z=StandardScaler().fit_transform(D[pred]);km=KMeans(n_clusters=2,n_init=50,random_state=20261204).fit(z);rng=np.random.default_rng(20261204);ari=[]
for i in range(50):
 ix=rng.choice(len(D),160,replace=False); zz=StandardScaler().fit_transform(D.iloc[ix][pred]); f=KMeans(n_clusters=2,n_init=20,random_state=i).fit(zz);ari.append(adjusted_rand_score(km.labels_[ix],f.labels_))
rev=data.assign(PR1=6-data.PR1,PR2=6-data.PR2)
# compare previous expected numerical results to exact reread
assert abs(kmo-.909)<.001 and abs(model.rsquared-.5225)<.0001
summary={'source':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'n':len(D),'response_rows':len(source),'raw_item_alpha':alpha(data),'reverse_item_alpha':alpha(rev),'kmo':kmo,'bartlett_chi2':bart,'bartlett_df':78,'flag70':int(D.flag70.sum()),'all_same':int((D.maxsame==13).sum()),'original_variables_including_id':21,'derived_variables':len(D.columns)-20,'diagnostics':diag,'cluster_ari_median':float(np.median(ari)),'cluster_ari_p10':float(np.quantile(ari,.1)),'cluster_ari_min':float(min(ari)),'cluster_silhouette':float(silhouette_score(z,km.labels_)),'status':'Python actual calculations; IBM SPSS not executed'}
(P/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False,indent=2))
# Generate SPSS syntax with numeric value labels. No path-dependent Chinese folder name.
s=['* Requires IBM SPSS Statistics desktop. Edit CD to extracted folder before Run All.','CD "C:\\zhou_formal_v1".','SET UNICODE=ON.','OUTPUT NEW.']
for f,cols in [('demographics',list(coded.columns)),('items',items)]:
 s += [f"GET DATA /TYPE=TXT /FILE='{f}_numeric.csv' /ENCODING='UTF8'",' /DELCASE=LINE /DELIMITERS=\',\' /QUALIFIER=\'"\' /ARRANGEMENT=DELIMITED /FIRSTCASE=2',' /VARIABLES=id F8.0 '+' '.join(v+' F2.0' for v in cols)+'.','SORT CASES BY id.',f"SAVE OUTFILE='{f}.sav'."]
s += ["MATCH FILES /FILE='demographics.sav' /IN=indemo /FILE='items.sav' /IN=initem /BY id.","EXECUTE.","FREQUENCIES VARIABLES=indemo initem.","AGGREGATE /OUTFILE=* MODE=ADDVARIABLES /BREAK=id /idcount=N.","FREQUENCIES VARIABLES=idcount.","VARIABLE LEVEL id (NOMINAL).", "VARIABLE LABELS id '受访者编号'."]
for name,(label,measure,levels) in mappings.items():
 s += [f"VARIABLE LABELS {name} '{label}'.",f'VARIABLE LEVEL {name} ({measure.upper()}).','VALUE LABELS '+name+' '+' '.join(f"{i+1} '{cn}'" for i,(_,cn) in enumerate(levels))+'.']
s += ['VARIABLE LABELS '+' '.join(f"{v} '{labels[v]}'" for v in items)+'.','VALUE LABELS '+' '.join(items)+" 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.",'VARIABLE LEVEL '+' '.join(items)+' (ORDINAL).']
for k,v in scales.items():s += [f"COMPUTE {k}=MEAN.{len(v)}({','.join(v)}).",f"VARIABLE LABELS {k} '{scale_names[k]}'."]
s += ['COMPUTE pr_rev=6-pr.','COMPUTE age2=(agegrp>=2).','COMPUTE care2=(care>=2).', 'COUNT f1='+ ' '.join(items)+' (1).']
for i in range(2,6):s += [f'COUNT f{i}='+' '.join(items)+f' ({i}).']
s += ['COMPUTE maxsame=MAX(f1,f2,f3,f4,f5).','COMPUTE flag70=(maxsame>=10).','VALUE LABELS age2 0 \'60–74岁\' 1 \'75岁及以上\' /care2 0 \'完全自理\' 1 \'需要帮助或依赖\' /flag70 0 \'未达到\' 1 \'达到\'.','VARIABLE LEVEL pu peou ui its pv pr pr_rev maxsame (SCALE) age2 care2 flag70 (NOMINAL).','EXECUTE.','FREQUENCIES VARIABLES=gender agegrp educ income care living exper flag70 maxsame '+' '.join(items)+'.','DESCRIPTIVES VARIABLES=pu peou ui its pv pr /STATISTICS=MEAN STDDEV MIN MAX.','EXAMINE VARIABLES=ui BY gender /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES.']
for g in ['gender','age2','care2']:
 a,b=(1,2) if g=='gender' else (0,1);s += [f'T-TEST GROUPS={g}({a} {b}) /VARIABLES=ui /CRITERIA=CI(.95).']
for g in ['educ','income','living']:s += [f'ONEWAY ui BY {g} /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH'+(' /POSTHOC=GH ALPHA(.05)' if g=='living' else '')+'.']
for k,v in {'all':items,**scales}.items():s += ['RELIABILITY /VARIABLES='+' '.join(v)+f" /SCALE('{k}') ALL /MODEL=ALPHA."]
s += ['NONPAR CORR /VARIABLES=pu peou ui its pv pr /PRINT=SPEARMAN TWOTAIL /MISSING=LISTWISE.','REGRESSION /MISSING LISTWISE /STATISTICS COEFF OUTS R ANOVA COLLIN TOL CI(95) /DEPENDENT ui /METHOD=ENTER pu peou its pv pr /SCATTERPLOT=(*ZPRED,*ZRESID) /RESIDUALS HISTOGRAM(ZRESID) NORMPROB(ZRESID).', '* Standard OLS output. HC3 supplemental Python table uses t reference.','FACTOR /VARIABLES '+' '.join(items)+' /MISSING LISTWISE /PRINT INITIAL KMO EXTRACTION ROTATION /PLOT EIGEN /CRITERIA FACTORS(2) ITERATE(100) /EXTRACTION PAF /ROTATION OBLIMIN.','DESCRIPTIVES VARIABLES=pu peou its pv pr /SAVE.','QUICK CLUSTER Zpu Zpeou Zits Zpv Zpr /CRITERIA=CLUSTER(2) MXITER(100) /SAVE=CLUSTER(group2) /PRINT=INITIAL CLUSTER.', 'MEANS TABLES=pu peou its pv pr ui BY group2 /CELLS=COUNT MEAN STDDEV.', '* Sensitivity: do not permanently discard flagged rows.', 'TEMPORARY.','SELECT IF flag70=0.','REGRESSION /STATISTICS COEFF R ANOVA CI(95) /DEPENDENT ui /METHOD=ENTER pu peou its pv pr.', 'REGRESSION /STATISTICS COEFF R ANOVA CI(95) /DEPENDENT ui /METHOD=ENTER pu peou its pv pr_rev.',"SAVE OUTFILE='zhou_analysis.sav'.","OUTPUT SAVE OUTFILE='zhou_analysis.spv'."]
(P/'run_in_spss.sps').write_text('\n'.join(s)+'\n',encoding='utf-8-sig')
