import pandas as pd
import re
from neo4j import GraphDatabase


df = pd.read_csv('new_file3.csv')

df = df.dropna(subset=['height', 'width'])

df['artwork'] = df['artwork'].astype(str)
df['date'] = df['date'].astype(str)
df['height'] = df['height'].astype(float)
df['width'] = df['width'].astype(float)
df['classification'] = df['classification'].astype(str)
df['artist'] = df['artist'].astype(str)
df['artist bio'] = df['artist bio'].astype(str)
df['nationality'] = df['nationality'].astype(str)
df['gender'] = df['gender'].astype(str)

uri = "bolt://localhost:7687"
username = "neo4j"
password = "12345678"

driver = GraphDatabase.driver(uri, auth=(username, password))

def create_nodes(tx, classification, artwork, date, height, width, artists):

    query_artwork = (
        "MERGE (c:Classification {name: $classification}) "
        "MERGE (a:Artwork {title: $artwork, date: $date, height: $height, width: $width}) "
        "MERGE (a)-[:CLASSIFIED_AS]->(c) "
        "MERGE (a)<-[:CLASSIFIES]-(c) "
    )
    tx.run(query_artwork, classification=classification, artwork=artwork, date=date, height=height, width=width)


    for artist in artists:
        artist_name, artist_bio, nationality, gender = artist
        query_artist = (
            "MERGE (ar:Artist {name: $artist_name, bio: $artist_bio, nationality: $nationality, gender: $gender}) "
            "WITH ar "
            "MATCH (a:Artwork {title: $artwork}) "
            "MERGE (ar)-[:CREATED]->(a) "
            "MERGE (a)-[:CREATED_BY]->(ar) "
        )
        tx.run(query_artist, artist_name=artist_name, artist_bio=artist_bio, nationality=nationality, gender=gender,
               artwork=artwork)

    artist_nodes = [artist[0] for artist in artists]
    if len(artist_nodes) > 1:
        for i in range(len(artist_nodes)):
            for j in range(i + 1, len(artist_nodes)):
                query_collaboration = (
                    "MATCH (ar1:Artist {name: $artist1}), (ar2:Artist {name: $artist2}) "
                    "MERGE (ar1)-[:COLLABORATED_WITH]->(ar2) "
                    "MERGE (ar1)<-[:COLLABORATED_WITH]-(ar2) "
                )
                tx.run(query_collaboration, artist1=artist_nodes[i], artist2=artist_nodes[j])


def extract_info(field, pattern):
    matches = re.findall(pattern, field)
    return [match.strip() for match in matches]


def load_data_to_neo4j(df):
    with driver.session() as session:
        for index, row in df.iterrows():
            try:
                artists_names = row['artist'].split(', ')
                artists_bios = row['artist bio'][1:-1].split(') (')
                artists_nationalities = row['nationality'][1:-1].split(') (')
                artists_genders = row['gender'][1:-1].split(') (')

                artists = []
                for i in range(len(artists_names)):
                    artists.append((artists_names[i], artists_bios[i], artists_nationalities[i], artists_genders[i]))

                session.execute_write(create_nodes, row['classification'], row['artwork'], row['date'], row['height'],
                                      row['width'], artists)
            except Exception as e:
                print(f"Error processing row {index}: {e}")


load_data_to_neo4j(df)

driver.close()
