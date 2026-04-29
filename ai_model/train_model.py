import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import joblib

data = {
'income':[20000,50000,30000,70000,40000],
'loan':[10000,20000,15000,30000,12000],
'credit':[600,750,650,800,700],
'tenure':[12,24,18,36,12],
'approve':[0,1,0,1,1]
}

df=pd.DataFrame(data)

X=df[['income','loan','credit','tenure']]
y=df['approve']

model=DecisionTreeClassifier()

model.fit(X,y)

joblib.dump(model,'model.pkl')

print("Model Created")