import pandas as pd


df = pd.read_csv('Artworks.csv')


df['TitlePrefix'] = df['Title'].apply(lambda x: x.split(',')[0] if pd.notnull(x) else '')


df_filtered = df.drop_duplicates(subset='TitlePrefix')


filtered_df = pd.DataFrame()


filtered_df['artwork'] = df_filtered['Title']
filtered_df['date'] = df_filtered['Date']
filtered_df['height'] = df_filtered['Height (cm)']
filtered_df['width'] = df_filtered['Width (cm)']
filtered_df['classification'] = df_filtered['Classification']


filtered_df['artist'] = df_filtered['Artist']
filtered_df['artist bio'] = df_filtered['ArtistBio']
filtered_df['nationality'] = df_filtered['Nationality']
filtered_df['gender'] = df_filtered['Gender']


filtered_df.to_csv('new_file3.csv', index=False)
