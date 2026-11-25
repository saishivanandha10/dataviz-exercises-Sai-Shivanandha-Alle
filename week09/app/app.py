import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data Ingestion
DATA = Path(__file__).parent.parent / "data" / "world_happiness_2023.csv"
df = pd.read_csv(DATA)
df.columns = ['Country','Region','Score','GDP','Social_Support',
              'Life_Expectancy','Freedom','Generosity','Corruption']

# Side bar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)

# filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean()-df['Score'].mean():+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1,'Score')['Country'].values[0])

st.divider()

# Chart 1: top bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white', title=f'Happiest {top_n} Countries in 2023 - {selected_region}')

fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]),
                  height=600)

st.plotly_chart(fig, width='stretch')

st.divider()

# Chart 2 (class exercise): diverging colour scale around the global average
global_avg = df['Score'].mean()

gap_df = filtered.copy()
gap_df['Gap'] = gap_df['Score'] - global_avg

# top N and bottom N of the selection (drop duplicates for small regions)
extremes = (pd.concat([gap_df.nlargest(top_n, 'Gap'), gap_df.nsmallest(top_n, 'Gap')])
              .drop_duplicates('Country')
              .sort_values('Gap'))

# symmetric colour range so that 0 is exactly the neutral (white) midpoint
limit = max(abs(extremes['Gap'].min()), abs(extremes['Gap'].max()))

fig2 = px.bar(extremes, x='Gap', y='Country', orientation='h',
              color='Gap', color_continuous_scale='RdBu',
              color_continuous_midpoint=0, range_color=[-limit, limit],
              labels={'Gap': 'Score vs global average', 'Country': ''},
              template='plotly_white',
              title=f'Distance from the Global Average Score - {selected_region}')

# annotate the midpoint
fig2.add_vline(x=0, line_width=2, line_dash='dash', line_color='black',
               annotation_text=f"Global average = {global_avg:.2f}",
               annotation_position='top')

fig2.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                   height=max(400, 22 * len(extremes) + 150),
                   coloraxis_colorbar=dict(title='Gap'),
                   margin=dict(t=90))

st.plotly_chart(fig2, width='stretch')
st.caption("Blue = happier than the global average, red = less happy. "
           f"Shows the {top_n} highest and {top_n} lowest countries in the selected region.")

st.divider()
st.caption("Built with Streamlit + Plotly")
