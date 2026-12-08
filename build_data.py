"""Deterministic preparation and independent raw-table reconciliations.
Run from anywhere: python build_data.py. No network or credentials required.
"""
from pathlib import Path
import pandas as pd
import numpy as np
import json, shutil, time, hashlib, csv, sys
import duckdb

ROOT=Path(__file__).resolve().parent
PROJECTS=['01_Airport_Passenger_Experience','02_Flight_Reliability_and_Disruption','03_International_Route_Demand_and_Capacity']
SCHEMAS={}; CHECKS=[]; SUMMARY={}

def check(project,name,condition,detail=''):
    CHECKS.append({'project':project,'check':name,'status':'PASS' if bool(condition) else 'FAIL','detail':str(detail)})
    if not condition: print('FAILED',project,name,detail,flush=True)

def write(project,name,df,key=None,grain='',types=None):
    p=ROOT/PROJECTS[project-1]/'data'/'model';p.mkdir(parents=True,exist_ok=True)
    df.to_csv(p/f'{name}.csv',index=False,date_format='%Y-%m-%d',lineterminator='\n')
    df.to_parquet(p/f'{name}.parquet',index=False)
    cols=[]
    for col in df:
        if types and col in types: typ=types[col]
        elif pd.api.types.is_datetime64_any_dtype(df[col]):typ='dateTime'
        elif pd.api.types.is_integer_dtype(df[col]):typ='int64'
        elif pd.api.types.is_float_dtype(df[col]):typ='double'
        elif pd.api.types.is_bool_dtype(df[col]):typ='boolean'
        else:typ='string'
        cols.append({'name':col,'type':typ,'nulls':int(df[col].isna().sum())})
    SCHEMAS.setdefault(str(project),{})[name]={'rows':len(df),'key':key,'grain':grain,'columns':cols,'csv_bytes':(p/f'{name}.csv').stat().st_size}
    if key:check(project,name+' key unique and present',not df.duplicated(key).any() and not df[key].isna().any().any())

def date_table(start,end):
    d=pd.DataFrame({'Date':pd.date_range(start,end)})
    d['Year']=d.Date.dt.year;d['MonthNumber']=d.Date.dt.month;d['MonthName']=d.Date.dt.strftime('%b')
    d['YearMonth']=d.Date.dt.strftime('%Y-%m');d['Quarter']='Q'+d.Date.dt.quarter.astype(str)
    d['DayOfWeek']=d.Date.dt.day_name();return d

def cloud_raw(project,df):
    p=ROOT/PROJECTS[project-1]/'data'/'cloud';p.mkdir(parents=True,exist_ok=True)
    # String landing schema deliberately keeps safe-casting explicit in GoogleSQL.
    df.astype('string').to_parquet(p/'source_projection.parquet',index=False)

def survey():
    folder=ROOT/PROJECTS[0]; raw=folder/'data'/'raw';look=folder/'data'/'dictionaries'
    raw.mkdir(parents=True,exist_ok=True);look.mkdir(parents=True,exist_ok=True)
    if (ROOT/'sfo.csv').exists():shutil.copyfile(ROOT/'sfo.csv',raw/'sfo_2018.csv')
    if (ROOT/'sfo_metadata.json').exists():shutil.copyfile(ROOT/'sfo_metadata.json',look/'DataSF_metadata.json')
    df=pd.read_csv(raw/'sfo_2018.csv');df.columns=df.columns.str.strip()
    purposes={0:'Unknown / no response',1:'Business / work',2:'Leisure / vacation',3:'Visit friends / relatives',4:'School',5:'Conference',6:'Family / social event',7:'Other',10:'Escort / personal / medical',11:'Military',12:'Volunteer / political / religious',13:'Moving / between homes'}
    freq={0:'Unknown / multiple',1:'1 time',2:'2 times',3:'3-6 times',4:'7-12 times',5:'13-24 times',6:'More than 24 times'}
    # Q2 is multi-response. Preserve all slots; display mutually exclusive sets,
    # never call the first listed response the respondent's primary purpose.
    def purpose_group(row):
        codes=sorted(set(int(v) for v in row if pd.notna(v) and int(v)!=0))
        return purposes.get(codes[0],'Unknown code') if len(codes)==1 else ('Multiple purposes' if codes else purposes[0])
    respondent=pd.DataFrame({'RespondentID':df.RESPNUM.astype(int),'BoardingArea':df.BAREA.str.strip(),
      'PurposeGroup':df[['Q2PURP1','Q2PURP2','Q2PURP3']].apply(purpose_group,axis=1),
      'FrequencyCode':df.Q5TIMESFLOWN.astype(int),'Frequency':df.Q5TIMESFLOWN.map(freq),
      'Airline':df.AIRLINE,'Destination':df.DESTINATION,'InterviewDayOfMonth':df.INTDATE.astype(int),
      'SurveyYear':2018,'Weight':df.WEIGHT,'Purpose1Code':df.Q2PURP1.astype('Int64'),
      'Purpose2Code':df.Q2PURP2.astype('Int64'),'Purpose3Code':df.Q2PURP3.astype('Int64')})
    nps=pd.to_numeric(df.NETPRO,errors='coerce');valid=nps.between(0,10)
    respondent['Recommendation']=nps.where(valid).astype('Int64')
    respondent['RecommendationValid']=valid.astype(int)
    respondent['RecommendationValidWeight']=np.where(valid,df.WEIGHT,0)
    respondent['PromoterWeight']=np.where(valid & nps.ge(9),df.WEIGHT,0)
    respondent['DetractorWeight']=np.where(valid & nps.le(6),df.WEIGHT,0)
    labels={'Q7ART':'Artwork','Q7FOOD':'Restaurants','Q7STORE':'Shops','Q7SIGN':'Indoor signs','Q7WALKWAY':'Lifts and walkways','Q7SCREENS':'Flight information screens','Q7INFODOWN':'Information - arrivals','Q7INFOUP':'Information - departures','Q7WIFI':'Wi-Fi','Q7ROADS':'Road signs','Q7PARK':'Parking','Q7AIRTRAIN':'AirTrain','Q7LTPARKING':'Long-term parking shuttle','Q7RENTAL':'Rental car centre','Q7ALL':'Airport overall','Q9Boarding':'Boarding cleanliness','Q9AirTrain':'AirTrain cleanliness','Q9Rental':'Rental centre cleanliness','Q9Food':'Restaurant cleanliness','Q9Restroom':'Restroom cleanliness','Q9All':'Overall cleanliness','Q10Safe':'Feeling safe','Q13GETRATE':'Getting to airport','Q14FIND':'Finding your way','Q14PASSTHRU':'Security and screening'}
    questions=[]
    for order,(code,label) in enumerate(labels.items(),1):
        group='Service rating' if code.startswith('Q7') else 'Cleanliness' if code.startswith('Q9') else 'Safety' if code=='Q10Safe' else 'Ease of journey'
        anchors={'Service rating':'1 Unacceptable; 5 Outstanding','Cleanliness':'1 Dirty; 3 Average; 5 Clean','Safety':'1 Not safe at all; 3 Neutral; 5 Extremely safe','Ease of journey':'1 Difficult; 3 Average; 5 Easy'}[group]
        questions.append({'QuestionCode':code,'Question':label,'QuestionGroup':group,'Scale':anchors,'Minimum':1,'Maximum':5,'SortOrder':order,'IsTouchpoint':int(code.startswith('Q7') and code!='Q7ALL')})
    q=pd.DataFrame(questions)
    cloud_raw(1,df[['RESPNUM','BAREA','Q2PURP1','Q2PURP2','Q2PURP3','Q5TIMESFLOWN','WEIGHT','NETPRO',*labels]])
    ratings=df[['RESPNUM','WEIGHT',*labels]].melt(id_vars=['RESPNUM','WEIGHT'],var_name='QuestionCode',value_name='RawResponse').rename(columns={'RESPNUM':'RespondentID','WEIGHT':'Weight'})
    num=pd.to_numeric(ratings.RawResponse,errors='coerce');valid=num.between(1,5)
    ratings['Rating']=num.where(valid).astype('Int64');ratings['ValidResponse']=valid.astype(int)
    ratings['ResponseStatus']=np.select([valid,num.eq(6),num.eq(0)|num.isna()],['Valid','Not applicable / never used','Blank / no response'],default='Invalid code')
    ratings['ValidWeight']=np.where(valid,ratings.Weight,0)
    ratings['WeightedScore']=np.where(valid,num*ratings.Weight,0)
    ratings['TopTwoWeight']=np.where(valid & num.ge(4),ratings.Weight,0)
    ratings['LowRatingWeight']=np.where(valid & num.le(2),ratings.Weight,0)
    ratings['ValidWeightSquared']=np.where(valid,ratings.Weight**2,0)
    ratings['RawResponse']=ratings.RawResponse.fillna('').astype(str)
    check(1,'Weight positive and complete',df.WEIGHT.notna().all() and df.WEIGHT.gt(0).all())
    check(1,'Respondent-question pairs unique',not ratings.duplicated(['RespondentID','QuestionCode']).any())
    check(1,'All invalid ratings excluded',ratings.loc[~valid,'Rating'].isna().all())
    check(1,'Question coverage preserves all respondents',len(ratings)==len(df)*len(q))
    check(1,'Question foreign keys valid',set(ratings.QuestionCode)<=set(q.QuestionCode))
    write(1,'DimRespondent',respondent,'RespondentID','One source respondent, survey year 2018')
    write(1,'DimQuestion',q,'QuestionCode','One independently defined survey question')
    write(1,'FactRating',ratings,['RespondentID','QuestionCode'],'One source respondent-question, including nonresponses')
    q.to_csv(look/'Used_Question_Definitions.csv',index=False)
    pd.DataFrame(purposes.items(),columns=['Code','Purpose']).to_csv(look/'Trip_Purpose_Codes.csv',index=False)
    pd.DataFrame(freq.items(),columns=['Code','Frequency']).to_csv(look/'Frequency_Codes.csv',index=False)
    c=duckdb.connect();c.register('raw',df)
    sql="""SELECT COUNT(*) respondents,
        COUNT(TRY_CAST(Q7ALL AS INTEGER)) valid_n,
        SUM(CASE WHEN TRY_CAST(Q7ALL AS INTEGER) BETWEEN 1 AND 5 THEN WEIGHT*TRY_CAST(Q7ALL AS INTEGER) END)/SUM(CASE WHEN TRY_CAST(Q7ALL AS INTEGER) BETWEEN 1 AND 5 THEN WEIGHT END) mean,
        SUM(CASE WHEN TRY_CAST(Q7ALL AS INTEGER) BETWEEN 4 AND 5 THEN WEIGHT ELSE 0 END)/SUM(CASE WHEN TRY_CAST(Q7ALL AS INTEGER) BETWEEN 1 AND 5 THEN WEIGHT END) ttb,
        100*(SUM(CASE WHEN NETPRO BETWEEN 9 AND 10 THEN WEIGHT ELSE 0 END)-SUM(CASE WHEN NETPRO BETWEEN 0 AND 6 THEN WEIGHT ELSE 0 END))/SUM(CASE WHEN NETPRO BETWEEN 0 AND 10 THEN WEIGHT END) nps FROM raw"""
    result=c.execute(sql).fetchdf().iloc[0].to_dict(); overall=ratings[ratings.QuestionCode.eq('Q7ALL')]
    metrics={'respondents':len(respondent),'valid_n':int(overall.ValidResponse.sum()),'mean':overall.WeightedScore.sum()/overall.ValidWeight.sum(),'ttb':overall.TopTwoWeight.sum()/overall.ValidWeight.sum(),'nps':100*(respondent.PromoterWeight.sum()-respondent.DetractorWeight.sum())/respondent.RecommendationValidWeight.sum()}
    for k in metrics:check(1,'Raw SQL reconciliation: '+k,np.isclose(metrics[k],result[k]),f'prepared={metrics[k]} raw_sql={result[k]}')
    agg=ratings.groupby('QuestionCode').agg(ValidN=('ValidResponse','sum'),ValidWeight=('ValidWeight','sum'),TopTwoWeight=('TopTwoWeight','sum'),WeightedScore=('WeightedScore','sum')).reset_index().merge(q,on='QuestionCode')
    agg['TopTwoRate']=agg.TopTwoWeight/agg.ValidWeight;agg['WeightedMean']=agg.WeightedScore/agg.ValidWeight;agg['Coverage']=agg.ValidN/len(df)
    (folder/'validation').mkdir(exist_ok=True);agg.to_csv(folder/'validation'/'question_reconciliation.csv',index=False)
    touch=agg[agg.IsTouchpoint.eq(1)].sort_values('TopTwoRate')
    SUMMARY['1']={**metrics,'coverage':metrics['valid_n']/len(df),'rating_rows':len(ratings),'weight_sum':df.WEIGHT.sum(),'weight_min':df.WEIGHT.min(),'weight_max':df.WEIGHT.max(),'nps_valid_n':int(valid.sum()),'touchpoints':touch[['Question','ValidN','TopTwoRate','WeightedMean','Coverage']].to_dict('records')}
    SUMMARY['1']['nps_valid_n']=int(respondent.RecommendationValid.sum())
    SUMMARY['1']['invalid_by_question']=ratings[ratings.ValidResponse.eq(0)].groupby('QuestionCode').size().to_dict()

def flights():
    folder=ROOT/PROJECTS[1];raw=folder/'data'/'raw'
    frames=[]
    use=['FlightDate','Reporting_Airline','DOT_ID_Reporting_Airline','Flight_Number_Reporting_Airline','OriginAirportID','Origin','OriginCityName','DestAirportID','Dest','DestCityName','CRSDepTime','DepTime','CRSArrTime','ArrTime','DepDelay','ArrDelay','ArrDelayMinutes','Cancelled','Diverted','CancellationCode','CRSElapsedTime','ActualElapsedTime','Distance','CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']
    for p in sorted(raw.glob('otp_*.csv.gz')):
        x=pd.read_csv(p,usecols=use,dtype={'CRSDepTime':'string','DepTime':'string','CRSArrTime':'string','ArrTime':'string','Flight_Number_Reporting_Airline':'string'})
        x['SourceFile']=p.name;x['SourceRow']=np.arange(1,len(x)+1);frames.append(x)
    d=pd.concat(frames,ignore_index=True)
    cloud_raw(2,d)
    check(2,'All 12 months present',pd.to_datetime(d.FlightDate).dt.month.nunique()==12)
    keycols=['FlightDate','DOT_ID_Reporting_Airline','Flight_Number_Reporting_Airline','OriginAirportID','DestAirportID','CRSDepTime']
    check(2,'Flight natural key unique',not d.duplicated(keycols).any(),keycols)
    d['FlightKey']=d[keycols].astype(str).agg('|'.join,axis=1)
    d['RouteKey']=d.OriginAirportID.astype(str)+'-'+d.DestAirportID.astype(str)
    def clock(v):
        if pd.isna(v) or v=='':return (pd.NA,pd.NA)
        i=int(float(v));h,m=divmod(i,100)
        if i==2400:return (0,1)
        if 0<=h<24 and 0<=m<60:return (60*h+m,0)
        return (pd.NA,pd.NA)
    timeparts=d.CRSDepTime.map(clock)
    minute=pd.Series([v[0] for v in timeparts],dtype='Int64')
    offsets=pd.Series([v[1] for v in timeparts],dtype='Int64')
    eligible=d.Cancelled.eq(0)&d.Diverted.eq(0)&d.ArrDelay.notna()
    arrival_band=np.select([d.Cancelled.eq(1),d.Diverted.eq(1),d.ArrDelay.isna(),d.ArrDelay.lt(0),d.ArrDelay.lt(15),d.ArrDelay.lt(60),d.ArrDelay.lt(180)],['Cancelled','Diverted','Unknown arrival','Early (<0)','0-14 min','15-59 min','60-179 min'],default='180+ min')
    bands=['Early (<0)','0-14 min','15-59 min','60-179 min','180+ min','Unknown arrival','Cancelled','Diverted']
    fact=pd.DataFrame({'FlightKey':d.FlightKey,'FlightDate':pd.to_datetime(d.FlightDate),'CarrierID':d.DOT_ID_Reporting_Airline.astype(int),'FlightNumber':d.Flight_Number_Reporting_Airline,
       'OriginAirportID':d.OriginAirportID.astype(int),'DestAirportID':d.DestAirportID.astype(int),'RouteKey':d.RouteKey,
       'CRSDepTime':d.CRSDepTime,'ScheduledDepartureMinute':minute,'ScheduledDepartureDayOffset':offsets,
       'DepartureBand':pd.cut(minute.astype(float),bins=[-1,359,719,1079,1439],labels=['00:00-05:59','06:00-11:59','12:00-17:59','18:00-23:59']).astype('string').fillna('Unknown'),
       'ArrivalDelay':d.ArrDelay,'NonnegativeArrivalDelay':d.ArrDelayMinutes,'DepartureDelay':d.DepDelay,
       'Cancelled':d.Cancelled.astype(int),'Diverted':d.Diverted.astype(int),'EligibleArrival':eligible.astype(int),'OnTimeArrival':(eligible & d.ArrDelay.lt(15)).astype(int),
       'ArrivalBand':arrival_band,'ArrivalBandSort':[bands.index(v) for v in arrival_band],
       'CancellationCode':d.CancellationCode.fillna('Not cancelled / unknown'),'DistanceMiles':d.Distance,
       'CarrierDelay':d.CarrierDelay,'WeatherDelay':d.WeatherDelay,'NASDelay':d.NASDelay,'SecurityDelay':d.SecurityDelay,'LateAircraftDelay':d.LateAircraftDelay,
       'SourceFile':d.SourceFile,'SourceRow':d.SourceRow})
    airports=pd.concat([d[['OriginAirportID','Origin','OriginCityName']].rename(columns={'OriginAirportID':'AirportID','Origin':'Airport','OriginCityName':'City'}),d[['DestAirportID','Dest','DestCityName']].rename(columns={'DestAirportID':'AirportID','Dest':'Airport','DestCityName':'City'})]).drop_duplicates()
    check(2,'Airport IDs have stable attributes',not airports.AirportID.duplicated().any())
    carrier=d[['DOT_ID_Reporting_Airline','Reporting_Airline']].drop_duplicates().rename(columns={'DOT_ID_Reporting_Airline':'CarrierID','Reporting_Airline':'Carrier'})
    route=d[['RouteKey','Origin','Dest']].drop_duplicates();route['Route']=route.Origin+' → '+route.Dest
    causecols=['CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']
    causes=fact.loc[fact.EligibleArrival.eq(1)&fact.ArrivalDelay.ge(15),['FlightKey',*causecols]].melt(id_vars='FlightKey',var_name='DelayCause',value_name='Minutes')
    causes=causes[causes.Minutes.notna()].copy()
    check(2,'No blank arrival treated as eligible',fact.loc[fact.ArrivalDelay.isna(),'EligibleArrival'].sum()==0)
    check(2,'On-time is a subset of eligible',fact.OnTimeArrival.sum()<=fact.EligibleArrival.sum())
    check(2,'No invalid scheduled clock values',minute.notna().all())
    check(2,'All records meet airport scope',(d.Origin.isin(['SFO','JFK'])|d.Dest.isin(['SFO','JFK'])).all())
    for role in ['Origin','Destination']:write(2,'Dim'+role,airports.copy(),'AirportID','One airport ID; independent role-playing dimension')
    write(2,'DimCarrier',carrier,'CarrierID','One DOT reporting carrier')
    write(2,'DimRoute',route,'RouteKey','One directional airport pair')
    write(2,'DimDate',date_table('2025-01-01','2025-12-31'),'Date','One calendar day')
    write(2,'FactFlight',fact,'FlightKey','One reporting-carrier scheduled flight')
    write(2,'FactDelayCause',causes,['FlightKey','DelayCause'],'One reported delay component per eligible delayed flight')
    c=duckdb.connect();c.register('raw',d)
    s=c.execute('''SELECT COUNT(*) scheduled, SUM(Cancelled) cancelled,SUM(Diverted) diverted,
      COUNT(*) FILTER(WHERE Cancelled=0 AND Diverted=0 AND ArrDelay IS NOT NULL) eligible,
      COUNT(*) FILTER(WHERE Cancelled=0 AND Diverted=0 AND ArrDelay<15) ontime,
      AVG(ArrDelay) FILTER(WHERE Cancelled=0 AND Diverted=0 AND ArrDelay IS NOT NULL) mean FROM raw''').fetchdf().iloc[0].to_dict()
    vals={'scheduled':len(fact),'cancelled':int(fact.Cancelled.sum()),'diverted':int(fact.Diverted.sum()),'eligible':int(fact.EligibleArrival.sum()),'ontime':int(fact.OnTimeArrival.sum()),'mean':float(fact.loc[fact.EligibleArrival.eq(1),'ArrivalDelay'].mean())}
    for k,v in vals.items():check(2,'Raw SQL reconciliation: '+k,np.isclose(v,s[k]),f'prepared={v} raw_sql={s[k]}')
    fact['Month']=fact.FlightDate.dt.strftime('%Y-%m')
    monthly=fact.groupby('Month').agg(Scheduled=('FlightKey','size'),Eligible=('EligibleArrival','sum'),OnTime=('OnTimeArrival','sum'),Cancelled=('Cancelled','sum'),Diverted=('Diverted','sum')).reset_index()
    monthly['OnTimeRate']=monthly.OnTime/monthly.Eligible;monthly['CancellationRate']=monthly.Cancelled/monthly.Scheduled
    (folder/'validation').mkdir(exist_ok=True);monthly.to_csv(folder/'validation/monthly_reconciliation.csv',index=False)
    origin=fact.merge(airports,left_on='OriginAirportID',right_on='AirportID').groupby('Airport').agg(Scheduled=('FlightKey','size'),Eligible=('EligibleArrival','sum'),OnTime=('OnTimeArrival','sum'),Cancelled=('Cancelled','sum'))
    origin['OnTimeRate']=origin.OnTime/origin.Eligible;origin['CancellationRate']=origin.Cancelled/origin.Scheduled
    SUMMARY['2']={**vals,'ontime_rate':vals['ontime']/vals['eligible'],'cancellation_rate':vals['cancelled']/vals['scheduled'],'diversion_rate':vals['diverted']/vals['scheduled'],
     'missing_arrival':int(fact.ArrivalDelay.isna().sum()),'missing_arrival_non_cancel_non_divert':int((fact.Cancelled.eq(0)&fact.Diverted.eq(0)&fact.ArrivalDelay.isna()).sum()),
     'monthly':monthly.to_dict('records'),'origin_hubs':origin.loc[['SFO','JFK']].reset_index().to_dict('records'),
     'cause_minutes':causes.groupby('DelayCause').Minutes.sum().to_dict(),'clock_2400':int(offsets.eq(1).sum()),'source_rows_scanned':sum(x['source_rows'] for x in json.loads((raw/'retrieval_manifest.json').read_text()))}

def traffic():
    folder=ROOT/PROJECTS[2];raw=folder/'data'/'raw';frames=[]
    for p in sorted(raw.glob('t100_international_*.zip')):
        x=pd.read_csv(p,dtype={'UNIQUE_CARRIER_ENTITY':'string','CLASS':'string'});x['SourceFile']=p.name;x['SourceRow']=np.arange(1,len(x)+1);frames.append(x)
    d=pd.concat(frames,ignore_index=True)
    cloud_raw(3,d)
    mask=d.CLASS.eq('F')&d.AIRCRAFT_CONFIG.isin([1,3]);f=d[mask].copy()
    grain=['YEAR','MONTH','AIRLINE_ID','UNIQUE_CARRIER_ENTITY','ORIGIN_AIRPORT_ID','DEST_AIRPORT_ID','AIRCRAFT_TYPE','AIRCRAFT_CONFIG','CLASS']
    check(3,'Natural segment grain unique',not f.duplicated(grain).any(),grain)
    check(3,'36 source months present',d[['YEAR','MONTH']].drop_duplicates().shape[0]==36)
    check(3,'No negative traffic or capacity',(f[['PASSENGERS','SEATS','DEPARTURES_PERFORMED']]>=0).all().all())
    check(3,'At least one US endpoint',((f.ORIGIN_COUNTRY=='US')|(f.DEST_COUNTRY=='US')).all())
    f['RouteKey']=f.ORIGIN_AIRPORT_ID.astype(str)+'-'+f.DEST_AIRPORT_ID.astype(str)
    f['SegmentKey']=f[grain].astype(str).agg('|'.join,axis=1)
    fact=pd.DataFrame({'SegmentKey':f.SegmentKey,'MonthDate':pd.to_datetime(dict(year=f.YEAR,month=f.MONTH,day=1)),
       'CarrierID':f.AIRLINE_ID.astype(int),'CarrierEntity':f.UNIQUE_CARRIER_ENTITY,'RouteKey':f.RouteKey,
       'AircraftType':f.AIRCRAFT_TYPE.astype(int),'AircraftConfig':f.AIRCRAFT_CONFIG.astype(int),'ServiceClass':f.CLASS,
       'Passengers':f.PASSENGERS.astype('Int64'),'Seats':f.SEATS.astype('Int64'),'DeparturesPerformed':f.DEPARTURES_PERFORMED.astype('Int64'),'DeparturesScheduled':f.DEPARTURES_SCHEDULED.astype('Int64'),
       'DistanceMiles':f.DISTANCE,'PassengerMiles':f.PASSENGERS*f.DISTANCE,'SeatMiles':f.SEATS*f.DISTANCE,
       'ZeroSeatsFlag':f.SEATS.eq(0).astype(int),'SourceFile':f.SourceFile,'SourceRow':f.SourceRow})
    carrier=f[['AIRLINE_ID','UNIQUE_CARRIER','UNIQUE_CARRIER_NAME']].drop_duplicates().rename(columns={'AIRLINE_ID':'CarrierID','UNIQUE_CARRIER':'Carrier','UNIQUE_CARRIER_NAME':'CarrierName'})
    # Some airlines rename during the three years; publish the latest observed
    # label per stable DOT ID, retaining original names in raw files.
    labelchanges=int(carrier.CarrierID.duplicated().sum());carrier=carrier.drop_duplicates('CarrierID',keep='last')
    routes=f[['RouteKey','ORIGIN_AIRPORT_ID','ORIGIN','ORIGIN_CITY_NAME','ORIGIN_COUNTRY_NAME','DEST_AIRPORT_ID','DEST','DEST_CITY_NAME','DEST_COUNTRY_NAME']].drop_duplicates('RouteKey',keep='last').rename(columns={'ORIGIN_AIRPORT_ID':'OriginAirportID','ORIGIN':'Origin','ORIGIN_CITY_NAME':'OriginCity','ORIGIN_COUNTRY_NAME':'OriginCountry','DEST_AIRPORT_ID':'DestinationAirportID','DEST':'Destination','DEST_CITY_NAME':'DestinationCity','DEST_COUNTRY_NAME':'DestinationCountry'})
    routes['Route']=routes.Origin+' → '+routes.Destination
    routes['Direction']=np.where(routes.OriginCountry.eq('United States'),'From US','To US')
    routes['DohaRoute']=np.where(routes.Origin.eq('DOH')|routes.Destination.eq('DOH'),'Doha-US','Other international-US')
    write(3,'DimCarrier',carrier,'CarrierID','One stable DOT carrier ID; latest label within snapshot')
    write(3,'DimRoute',routes,'RouteKey','One directional international segment with US endpoint')
    write(3,'DimDate',date_table('2023-01-01','2025-12-31'),'Date','One calendar day; fact uses first of each month')
    write(3,'FactSegment',fact,'SegmentKey','Month x carrier entity x directional segment x aircraft type/config x class')
    write(3,'CapacityScenario',pd.DataFrame({'Scenario':['Reduce seats 10%','Unchanged seats','Add seats 5%','Add seats 10%','Add seats 20%'],'CapacityChange':[-.1,0,.05,.1,.2]}),'Scenario','Disconnected analyst assumptions, not observed data')
    c=duckdb.connect();c.register('raw',d)
    s=c.execute("SELECT SUM(PASSENGERS) passengers,SUM(SEATS) seats,SUM(DEPARTURES_PERFORMED) departures,SUM(PASSENGERS)/SUM(SEATS) utilization,SUM(PASSENGERS*DISTANCE)/SUM(SEATS*DISTANCE) load_factor FROM raw WHERE CLASS='F' AND AIRCRAFT_CONFIG IN(1,3)").fetchdf().iloc[0].to_dict()
    vals={'passengers':int(fact.Passengers.sum()),'seats':int(fact.Seats.sum()),'departures':int(fact.DeparturesPerformed.sum()),'utilization':fact.Passengers.sum()/fact.Seats.sum(),'load_factor':fact.PassengerMiles.sum()/fact.SeatMiles.sum()}
    for k,v in vals.items():check(3,'Raw SQL reconciliation: '+k,np.isclose(v,s[k]),f'prepared={v} raw_sql={s[k]}')
    f['YearMonth']=f.YEAR.astype(str)+'-'+f.MONTH.astype(str).str.zfill(2)
    qr=f[f.UNIQUE_CARRIER.eq('QR') & (f.ORIGIN.eq('DOH')|f.DEST.eq('DOH'))]
    yearly=qr.groupby('YEAR').agg(Passengers=('PASSENGERS','sum'),Seats=('SEATS','sum'),Departures=('DEPARTURES_PERFORMED','sum'),Rows=('SegmentKey','size')).reset_index()
    yearly['Utilization']=yearly.Passengers/yearly.Seats
    qrmonthly=qr.groupby(['YEAR','MONTH']).agg(Passengers=('PASSENGERS','sum'),Seats=('SEATS','sum')).reset_index();qrmonthly['Utilization']=qrmonthly.Passengers/qrmonthly.Seats
    route25=qr[qr.YEAR.eq(2025)].groupby(['ORIGIN','DEST']).agg(Passengers=('PASSENGERS','sum'),Seats=('SEATS','sum')).reset_index();route25['Utilization']=route25.Passengers/route25.Seats
    (folder/'validation').mkdir(exist_ok=True)
    yearly.to_csv(folder/'validation/qatar_yearly_reconciliation.csv',index=False);qrmonthly.to_csv(folder/'validation/qatar_monthly_reconciliation.csv',index=False);route25.to_csv(folder/'validation/qatar_routes_2025.csv',index=False)
    excluded=d[~mask].groupby(['CLASS','AIRCRAFT_CONFIG']).size().reset_index(name='Rows');excluded.to_csv(folder/'validation/excluded_scope.csv',index=False)
    SUMMARY['3']={**vals,'raw_rows':len(d),'model_rows':len(f),'excluded_rows':int((~mask).sum()),'qr_rows':len(qr),'qatar_yearly':yearly.to_dict('records'),'qatar_monthly':qrmonthly.to_dict('records'),'qatar_routes_2025':route25.sort_values('Passengers',ascending=False).to_dict('records'),'zero_seat_rows':int(f.SEATS.eq(0).sum()),'carrier_label_changes':labelchanges,'qr_2025_us_airports':sorted(set(qr.loc[qr.YEAR.eq(2025),'ORIGIN'])|set(qr.loc[qr.YEAR.eq(2025),'DEST'])-{'DOH'})}

if __name__=='__main__':
    raise SystemExit('Use python rebuild.py for this standalone repository.')
