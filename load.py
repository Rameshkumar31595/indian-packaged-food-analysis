import pandas as pd 

#lets laod the data
df = pd.read_csv("en.openfoodfacts.org.products.csv.gz", sep="\t", nrows=300000, low_memory=False)

#Lets test the whether the data is loaded correctly
print("Data loaded successfully!")
print(df.head())
print(df.info())
print(df.describe())
print(df.shape)

#Now since the above is international Data, we will filter the data for India only
print("INDIAN DATA : \n")
india = df[df["countries_tags"].str.contains("en:india", na=False)]
print(len(india))