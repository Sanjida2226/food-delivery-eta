import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns, joblib, json
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
# Sir's dataset: Kaggle denkuznetz/food-delivery-time-prediction (1,000 rows, weather + traffic)
df=pd.read_csv('Food_Delivery_Times.csv'); print('Shape:',df.shape)
print('Missing:\n',df.isna().sum()); print('Duplicates:',df.duplicated().sum())
df=df.drop_duplicates().drop(columns=['Order_ID'])
sns.set_theme(style='whitegrid')
plt.figure(figsize=(8,5)); sns.histplot(df['Delivery_Time_min'],bins=30,kde=True); plt.title('Delivery Time Distribution'); plt.tight_layout(); plt.savefig('chart1_delivery_distribution.png',dpi=150); plt.close()
plt.figure(figsize=(8,6)); sns.heatmap(df.corr(numeric_only=True),annot=True,cmap='coolwarm',fmt='.2f'); plt.title('Correlation Heatmap'); plt.tight_layout(); plt.savefig('chart2_correlation_heatmap.png',dpi=150); plt.close()
plt.figure(figsize=(8,5)); sns.boxplot(data=df,x='Traffic_Level',y='Delivery_Time_min'); plt.title('Delivery Time by Traffic Level'); plt.tight_layout(); plt.savefig('chart3_traffic_boxplot.png',dpi=150); plt.close()
plt.figure(figsize=(8,5)); sns.scatterplot(data=df,x='Distance_km',y='Delivery_Time_min',hue='Traffic_Level'); plt.title('Distance vs Delivery Time'); plt.tight_layout(); plt.savefig('chart4_distance_scatter.png',dpi=150); plt.close()
X=df.drop(columns=['Delivery_Time_min']); y=df['Delivery_Time_min']
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,random_state=287)
num=['Distance_km','Preparation_Time_min','Courier_Experience_yrs']; cat=['Weather','Traffic_Level','Time_of_Day','Vehicle_Type']
pre=ColumnTransformer([('num',Pipeline([('imp',SimpleImputer(strategy='median')),('sc',StandardScaler())]),num),
 ('cat',Pipeline([('imp',SimpleImputer(strategy='most_frequent')),('oh',OneHotEncoder(handle_unknown='ignore'))]),cat)])
models={'Multiple Linear Regression':LinearRegression(),'Ridge Regression':Ridge(alpha=1.0),'Lasso Regression':Lasso(alpha=0.1),'Random Forest Regressor':RandomForestRegressor(n_estimators=300,random_state=287,n_jobs=-1)}
rows=[]
for name,m in models.items():
    p=Pipeline([('pre',pre),('model',m)]); p.fit(X_train,y_train); pred=p.predict(X_test)
    rows.append({'Model':name,'MAE':mean_absolute_error(y_test,pred),'RMSE':np.sqrt(mean_squared_error(y_test,pred)),'R2':r2_score(y_test,pred)})
res=pd.DataFrame(rows).sort_values('RMSE'); print(res.to_string(index=False)); res.to_csv('model_comparison.csv',index=False)
winner=res.iloc[0]['Model']; print('Winner:',winner)
grid=GridSearchCV(Pipeline([('pre',pre),('model',Lasso(max_iter=10000))]),{'model__alpha':[0.01,0.05,0.1,0.5,1.0]},cv=5,scoring='neg_root_mean_squared_error')
grid.fit(X_train,y_train); best=grid.best_estimator_; pred=best.predict(X_test)
metrics={'winner':winner,'best_params':str(grid.best_params_),'MAE':float(mean_absolute_error(y_test,pred)),'RMSE':float(np.sqrt(mean_squared_error(y_test,pred))),'R2':float(r2_score(y_test,pred))}
print(metrics); json.dump(metrics,open('best_model_metrics.json','w'),indent=2); joblib.dump(best,'model.pkl')
plt.figure(figsize=(7,6)); plt.scatter(y_test,pred,alpha=.6); plt.plot([y_test.min(),y_test.max()],[y_test.min(),y_test.max()],'r--'); plt.xlabel('Actual (min)'); plt.ylabel('Predicted (min)'); plt.title('Actual vs Predicted Delivery Time'); plt.tight_layout(); plt.savefig('chart5_actual_vs_predicted.png',dpi=150); plt.close()
scenarios=pd.DataFrame([
 {'Distance_km':3,'Weather':'Clear','Traffic_Level':'Low','Time_of_Day':'Morning','Vehicle_Type':'Bike','Preparation_Time_min':10,'Courier_Experience_yrs':5},
 {'Distance_km':10,'Weather':'Rainy','Traffic_Level':'High','Time_of_Day':'Evening','Vehicle_Type':'Scooter','Preparation_Time_min':20,'Courier_Experience_yrs':2},
 {'Distance_km':18,'Weather':'Snowy','Traffic_Level':'High','Time_of_Day':'Night','Vehicle_Type':'Car','Preparation_Time_min':28,'Courier_Experience_yrs':1}])
scenarios['Predicted_ETA_min']=best.predict(scenarios).round(1); print(scenarios.to_string(index=False)); scenarios.to_csv('test_scenarios.csv',index=False)
