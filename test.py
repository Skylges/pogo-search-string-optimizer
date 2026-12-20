import pandas as pd
from src.data_files import find_latest_file
from src.raid_attackers import load_raid_rankings


# open the pok.csv lookup table
pok_df = pd.read_csv("data/processed/pok.csv")

# Print the rows where the form has the text 'galar' in it, but the search_string does not have 'galar'.
filtered_df = pok_df[pok_df['form'].str.contains('galar', case=False, na=False) & ~pok_df['search_string'].str.contains('galar', case=False, na=False)]
print(filtered_df)
print("a")
# Print the rows where the form has the text 'hisui' in it, but the search_string does not have 'hisui'.
filtered_df = pok_df[pok_df['form'].str.contains('hisui', case=False, na=False) & ~pok_df['search_string'].str.contains('hisui', case=False, na=False)]
print(filtered_df)
print("b")
# Print the rows where the pvpoke_name has the text (Shadow), but the search_string does not have 'shadow'.
filtered_df = pok_df[pok_df['pvpoke_name'].str.contains(r'\(Shadow\)', case=False, na=False) & ~pok_df['search_string'].str.contains('shadow', case=False, na=False)]
print(filtered_df)
print("c")
# Print the rows where the pvpoke_name has the text (Shadow) AND some other text between brackets
filtered_df = pok_df[pok_df['pvpoke_name'].str.contains(r'\(Shadow\)', case=False, na=False) & pok_df['pvpoke_name'].str.contains(r'\(.*\)', case=False, na=False) & ~pok_df['search_string'].str.contains('shadow', case=False, na=False)]
print(filtered_df)