#!/usr/bin/env python
# coding: utf-8

# In[ ]:


###Updated Streamlit code with KPIS and Download
# import pandas and streamlit
import streamlit as st
import pandas as pd
from io import BytesIO

#wide view
st.set_page_config(page_title='Wage Analysis Tool',layout ='wide')

#title
st.title('Wage Analysis Tool')
st.caption('Payroll discrepancy and compliance auditing dashboard')

#inputs
file_name = st.file_uploader('Upload CSV File', type = 'csv')
store_name = st.text_input('Restaurant Name')
month = st.text_input('Month Audited')
threshold_minutes = st.number_input('Discrepancy Threshold (minutes)', value = 1)
discrepancies = pd.DataFrame()

#data process
if file_name:
    data = pd.read_csv(file_name)
    data = data[['Division Name 1','Last Name','First Name','Employee ID','Position','Job Title','Day', 'date', 'Task','Roster Start', 'Roster End', 'Actual Start', 'Actual End',
       'Pay Start', 'Pay End', 'Total Hours', 'break', 'Paid Break','Total Pay']]
    ###calculate hours
    data['roster_hours'] = (pd.to_datetime(data['Roster End'])-pd.to_datetime(data['Roster Start'])).dt.total_seconds() / 3600
    data['actual_hours'] = (pd.to_datetime(data['Actual End'])-pd.to_datetime(data['Actual Start'])).dt.total_seconds() / 3600
    data['pay_hours'] = (pd.to_datetime(data['Pay End'])-pd.to_datetime(data['Pay Start'])).dt.total_seconds() / 3600
    data['hours_diff'] = data['actual_hours']- data['pay_hours']
    threshold_hours = threshold_minutes/60
    discrepancies  = data[data['hours_diff'] >= threshold_hours]

###KPI
st.divider()
st.subheader('Summary KPIs')
col1, col2, col3, col4 =st.columns(4)
if file_name and not discrepancies.empty:
    total_records= len(data)
    total_discrepancies = len(discrepancies)
    discrepancy_rate = (total_discrepancies/total_records)*100
    avg_variance = discrepancies['hours_diff'].mean()
    col1.metric('Total Records', total_records)
    col2.metric('Discrepancies',total_discrepancies)
    col3.metric('Discrepancy %', round(discrepancy_rate,1))
    col4.metric('Average Variance (hours)', round(avg_variance,2))
else:
    col1.metric('Total Records', 0)
    col2.metric('Discrepancies',0)
    col3.metric('Discrepancy %', 0)
    col4.metric('Average Variance (hours)', 0)

###table
st.subheader('Discrepancies')
if not discrepancies.empty:
    st.dataframe(discrepancies[["Last Name", "First Name", "Day", "date", "roster_hours","actual_hours", "pay_hours", "hours_diff"]])
else:
    st.info('Upload a file to view discrepancies')

# chart
st.subheader('Variance by Employee')
discrepancies['Employee Name']=(discrepancies['First Name'] + ' ' + discrepancies['Last Name'])
chart_data =(discrepancies.groupby('Employee Name')['hours_diff'].sum().sort_values(ascending = False))
st.bar_chart(chart_data)

### download
def convert_df_to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine ='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name ='Discrepancies')
    return output.getvalue()

if not discrepancies.empty:
    excel_data=convert_df_to_excel(discrepancies)
    st.download_button(
        label = 'Download Discrepancy Report',
        data = excel_data,
        file_name = f"{store_name}_{month}_discrepancies.xlsx",
        mime = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


