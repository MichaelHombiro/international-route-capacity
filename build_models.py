"""Generate import-mode TMDL models, M queries, DAX and model contracts."""
from pathlib import Path
import json, uuid, csv
import pandas as pd

ROOT=Path(__file__).resolve().parent
PROJECTS=['01_Airport_Passenger_Experience','02_Flight_Reliability_and_Disruption','03_International_Route_Demand_and_Capacity']
S=json.loads((ROOT/'shared/model_schema.json').read_text())
REL={
1:[('FactRating','RespondentID','DimRespondent','RespondentID'),('FactRating','QuestionCode','DimQuestion','QuestionCode')],
2:[('FactFlight','FlightDate','DimDate','Date'),('FactFlight','CarrierID','DimCarrier','CarrierID'),('FactFlight','OriginAirportID','DimOrigin','AirportID'),('FactFlight','DestAirportID','DimDestination','AirportID'),('FactFlight','RouteKey','DimRoute','RouteKey'),('FactDelayCause','FlightKey','FactFlight','FlightKey')],
3:[('FactSegment','MonthDate','DimDate','Date'),('FactSegment','CarrierID','DimCarrier','CarrierID'),('FactSegment','RouteKey','DimRoute','RouteKey')]}
MEASURES={1:[],2:[],3:[]}
def m(p,name,dax,fmt,description,folder='KPIs'):
    MEASURES[p].append({'name':name,'expression':dax,'formatString':fmt,'description':description,'displayFolder':folder})

m(1,'Respondents','COUNTROWS(DimRespondent)','#,0','Unweighted source respondent count, never the number of unpivoted answers.')
m(1,'Valid respondents','IF(HASONEVALUE(DimQuestion[QuestionCode]), CALCULATE(DISTINCTCOUNT(FactRating[RespondentID]), FactRating[ValidResponse]=1))','#,0','Unweighted respondents with a 1-5 answer; blank when more than one question is in context.')
m(1,'Valid response coverage','DIVIDE([Valid respondents], [Respondents])','0.0%','Valid answers to the selected question divided by respondents in the segment.')
m(1,'Weighted mean','IF(HASONEVALUE(DimQuestion[QuestionCode]), DIVIDE(SUM(FactRating[WeightedScore]), SUM(FactRating[ValidWeight])))','0.00','Question-specific weighted mean of valid 1-5 ratings. No composite score.')
m(1,'Top two box','IF(HASONEVALUE(DimQuestion[QuestionCode]), DIVIDE(SUM(FactRating[TopTwoWeight]), SUM(FactRating[ValidWeight])))','0.0%','Weight of ratings 4-5 divided by weight of ratings 1-5, within one question.')
m(1,'Low rating share','IF(HASONEVALUE(DimQuestion[QuestionCode]), DIVIDE(SUM(FactRating[LowRatingWeight]), SUM(FactRating[ValidWeight])))','0.0%','Weighted share of ratings 1-2 among valid answers to one question.')
m(1,'Effective sample size','IF(HASONEVALUE(DimQuestion[QuestionCode]), DIVIDE(POWER(SUM(FactRating[ValidWeight]),2),SUM(FactRating[ValidWeightSquared])))','#,0.0','Kish effective sample size reflects unequal weights only; not a full survey design variance.')
m(1,'Sample flag','IF(NOT HASONEVALUE(DimQuestion[QuestionCode]), "Select one question", IF([Valid respondents]<30 || [Effective sample size]<30,"Low base - investigate cautiously","Base at least 30"))','','Analyst screening rule, not a guarantee of statistical reliability.','Quality')
m(1,'Heatmap colour','IF(ISBLANK([Top two box]),"#FFFFFF", IF([Valid respondents]<30,"#E5E7EB",IF([Top two box]<0.60,"#F2D5DD",IF([Top two box]<0.80,"#FFF0CC","#D8EAE4"))))','','Text colour code for matrix cell backgrounds. Thresholds are descriptive analyst bands.','Formatting')
for name,base,fmt,desc in [('Overall rating','Weighted mean','0.00','Weighted mean for Q7ALL.'),('Overall top two box','Top two box','0.0%','Weighted 4-5 share for Q7ALL.'),('Overall valid respondents','Valid respondents','#,0','Unweighted valid Q7ALL sample.'),('Overall coverage','Valid response coverage','0.0%','Unweighted Q7ALL response coverage.')]:
    m(1,name,f'CALCULATE([{base}], REMOVEFILTERS(DimQuestion), DimQuestion[QuestionCode]="Q7ALL")',fmt,desc)
m(1,'Recommendation valid respondents','SUM(DimRespondent[RecommendationValid])','#,0','Respondents with the actual NETPRO recommendation score 0-10.')
m(1,'Weighted NPS','100 * DIVIDE(SUM(DimRespondent[PromoterWeight])-SUM(DimRespondent[DetractorWeight]),SUM(DimRespondent[RecommendationValidWeight]))','0.0','Recommendation question only: 9-10 promoters, 0-6 detractors, 7-8 passives; 11/blank excluded. Range -100 to 100.')
m(1,'Journey title','"Touchpoints | " & SELECTEDVALUE(DimRespondent[BoardingArea],"all boarding areas") & " | weighted 2018 results"','','Dynamic context for journey charts.','Formatting')

m(2,'Scheduled flights','COUNTROWS(FactFlight)','#,0','All reporting-carrier scheduled records touching SFO or JFK, within current filters.')
m(2,'Eligible arrivals','SUM(FactFlight[EligibleArrival])','#,0','Non-cancelled, non-diverted flights with a valid signed arrival delay.')
m(2,'On time arrivals','SUM(FactFlight[OnTimeArrival])','#,0','Eligible arrival delay less than 15 minutes.')
m(2,'On time arrival rate','DIVIDE([On time arrivals],[Eligible arrivals])','0.0%','Eligible on-time arrivals / eligible arrivals; not all scheduled flights.')
m(2,'Cancelled flights','SUM(FactFlight[Cancelled])','#,0','Source cancellation flag equals 1.')
m(2,'Cancellation rate','DIVIDE([Cancelled flights],[Scheduled flights])','0.00%','Cancelled records / all scheduled records.')
m(2,'Diverted flights','SUM(FactFlight[Diverted])','#,0','Source diversion flag equals 1.')
m(2,'Diversion rate','DIVIDE([Diverted flights],[Scheduled flights])','0.00%','Diverted records / all scheduled records.')
m(2,'Mean signed arrival delay','CALCULATE(AVERAGE(FactFlight[ArrivalDelay]),FactFlight[EligibleArrival]=1)','0.0','Minutes, including negative early arrivals, among eligible flights.')
m(2,'Mean nonnegative arrival delay','CALCULATE(AVERAGE(FactFlight[NonnegativeArrivalDelay]),FactFlight[EligibleArrival]=1)','0.0','Mean of the source nonnegative arrival-delay field, among eligible flights.')
m(2,'P90 signed arrival delay','PERCENTILEX.INC(FILTER(FactFlight,FactFlight[EligibleArrival]=1),FactFlight[ArrivalDelay],0.9)','0.0','90th percentile of signed arrival delay among eligible flights.')
m(2,'Missing arrival records','COUNTROWS(FILTER(FactFlight,ISBLANK(FactFlight[ArrivalDelay])))','#,0','Includes cancellations and diversions; these are not assumed to be on time.','Quality')
m(2,'Unexpected missing arrivals','COUNTROWS(FILTER(FactFlight,FactFlight[Cancelled]=0 && FactFlight[Diverted]=0 && ISBLANK(FactFlight[ArrivalDelay])))','#,0','Missing signed arrival delay despite no cancellation/diversion flag.','Quality')
m(2,'Reported cause minutes','SUM(FactDelayCause[Minutes])','#,0','Reported components for eligible flights arriving 15+ minutes late; not all disruptions.')
m(2,'Cause reporting flights','DISTINCTCOUNT(FactDelayCause[FlightKey])','#,0','Eligible delayed flights with at least one nonblank reported cause component.')
m(2,'Cause minute share','DIVIDE([Reported cause minutes],CALCULATE([Reported cause minutes],REMOVEFILTERS(FactDelayCause[DelayCause])))','0.0%','Share of reported delay-cause minutes in the selected flight scope.')
m(2,'Volume flag','IF([Eligible arrivals]<100,"Low volume: eligible n < 100","Eligible n at least 100")','','Analyst comparison screen; not a statistical test.','Quality')
m(2,'Eligible arrival coverage','DIVIDE([Eligible arrivals],[Scheduled flights])','0.0%','Makes the on-time denominator visible relative to scheduled records.','Quality')
m(2,'Reliability title','"Reliability | " & FORMAT(MIN(DimDate[Date]),"mmm yyyy") & " to " & FORMAT(MAX(DimDate[Date]),"mmm yyyy")','','Dynamic selection title.','Formatting')

m(3,'Passenger segments','SUM(FactSegment[Passengers])','#,0','Observed passengers carried on non-stop segments, not unique travellers or unconstrained demand.')
m(3,'Available seats','SUM(FactSegment[Seats])','#,0','Period total seats; never multiplied by departures.')
m(3,'Departures performed','SUM(FactSegment[DeparturesPerformed])','#,0','Source period total departures performed.')
m(3,'Seat utilization','DIVIDE([Passenger segments],[Available seats])','0.0%','Ratio of period passenger totals to period seat totals; never an average of row percentages.')
m(3,'Distance weighted load factor','DIVIDE(SUM(FactSegment[PassengerMiles]),SUM(FactSegment[SeatMiles]))','0.0%','Passenger miles / available seat miles using statute miles.')
m(3,'Source segment rows','COUNTROWS(FactSegment)','#,0','Records at full source segment grain after service/configuration scope filters.','Quality')
m(3,'Zero seat rows','SUM(FactSegment[ZeroSeatsFlag])','#,0','Rows with zero seats retained for transparency; zero aggregate denominator returns blank.','Quality')
m(3,'Passenger segments prior year','CALCULATE([Passenger segments],DATEADD(DimDate[Date],-1,YEAR))','#,0','Prior-year same calendar date selection. Use year/month slicers, not arbitrary individual-day ranges.')
m(3,'Available seats prior year','CALCULATE([Available seats],DATEADD(DimDate[Date],-1,YEAR))','#,0','Prior-year seats for identical selected calendar months.')
m(3,'Comparable month count','VAR CurrentMonths=VALUES(FactSegment[MonthDate]) RETURN SUMX(CurrentMonths,VAR PriorMonth=EDATE(FactSegment[MonthDate],-12) RETURN IF(CALCULATE(COUNTROWS(FactSegment),REMOVEFILTERS(DimDate),REMOVEFILTERS(FactSegment[MonthDate]),TREATAS({PriorMonth},FactSegment[MonthDate]))>0,1,0))','#,0','Counts selected months with records in prior-year scope. Missing carrier-route months prevent a full-period growth value.','Quality')
m(3,'Passenger growth YoY','IF([Comparable month count]=DISTINCTCOUNT(FactSegment[MonthDate]) && [Comparable month count]>0,DIVIDE([Passenger segments]-[Passenger segments prior year],[Passenger segments prior year]))','0.0%','Same-month traffic growth; blank if prior-period records are incomplete in the selected carrier-route scope.')
m(3,'Seat growth YoY','IF([Comparable month count]=DISTINCTCOUNT(FactSegment[MonthDate]) && [Comparable month count]>0,DIVIDE([Available seats]-[Available seats prior year],[Available seats prior year]))','0.0%','Same-month seat growth with comparable-period coverage guard.')
m(3,'Scenario capacity change','SELECTEDVALUE(CapacityScenario[CapacityChange],0)','+0%;-0%;0%','Disconnected, explicitly hypothetical seat-capacity change; default zero.','Scenario')
m(3,'Scenario seats','[Available seats] * (1+[Scenario capacity change])','#,0','Hypothetical seats; no forecast of traffic response.','Scenario')
m(3,'Scenario utilization','DIVIDE([Passenger segments],[Scenario seats])','0.0%','Assumes unchanged observed passenger segments. Values above 100% flag infeasible capacity.','Scenario')
m(3,'Scenario capacity gap','[Scenario seats]-[Passenger segments]','#,0','Hypothetical available seats minus observed passengers; not a sales forecast.','Scenario')
m(3,'Scenario feasibility','IF([Scenario utilization]>1,"Infeasible at unchanged traffic","Arithmetic capacity sufficient; demand response unknown")','','Capacity arithmetic only; no profit or schedule recommendation.','Scenario')
m(3,'Capacity title','"Demand served and capacity | " & SELECTEDVALUE(DimCarrier[CarrierName],"all carriers")','','Dynamic title naming current comparison universe.','Formatting')

NOTES={
1:[('Scope','SFO historical 2018 survey; 2,809 respondents. Not Qatar Airways passenger data.'),('Weights','Publisher WEIGHT proportionally represents SFO passengers; sum approximately 2,809, not a traffic estimate.'),('Scale','Q7/Q9 valid 1-5. 0, BLANK and not applicable 6 excluded per question. Question groups have different anchors.'),('Multi-response','Trip-purpose grouping is single stated purpose, Multiple purposes or Unknown; all three source codes retained.'),('Recommendation','NETPRO uses the verified 0-10 recommendation scale; 11 is blank. NPS uses this question only.'),('Low sample','Flag unweighted n or Kish effective n below 30. Effective n does not capture clustered survey design.'),('Dates','The source identifies 2018 but INTDATE contains day numbers only; a complete fieldwork date is not fabricated.'),('Validation','Local table checks and independent SQL reconciliations passed. Desktop refresh, DAX execution and page rendering pending.'),('Inference','Touchpoint ranking is descriptive. Historical differences do not demonstrate a causal improvement opportunity today.')],
2:[('Scope','Every 2025 reporting-carrier record with origin or destination SFO/JFK. 485,063 records retained; no sampling.'),('On time','Signed arrival delay below 15 minutes, excluding cancelled/diverted and missing arrivals.'),('Other rates','Cancellation and diversion rates use all scheduled records. Compare denominators, not just percentages.'),('Arrival missingness','Source blanks remain missing. One record is neither cancelled nor diverted and has no arrival delay.'),('Time handling','Scheduled local HHMM converted to minutes; 2400 maps to 00:00 plus day offset 1. No timezone subtraction.'),('Causes','Delay causes describe reported components of eligible 15+ minute arrival delays; not every disruption.'),('Low volume','Eligible n below 100 is flagged. Scope differs from whole-airport totals for other airports connected to the two hubs.'),('No passenger impact','No bookings, connections, passenger counts or recovery effectiveness can be inferred from these records.'),('Validation','Local checks/reconciliations passed. Desktop, interaction checks, source refresh and PBIX export pending.')],
3:[('Product','international_segment_v1: stable full-grain imported fact with carrier, date and directional route dimensions.'),('Coverage','January 2023-December 2025; at least one U.S. endpoint. This is not Qatar Airways entire network.'),('Scope filter','Class F scheduled passenger/cargo; configurations 1 passenger and 3 combined. Other classes/configurations excluded and counted.'),('Metric','Passenger and seat fields are period totals. Utilization is sum(passengers)/sum(seats); load factor weights by distance.'),('Meaning','Counts are passenger segments, not unique travellers, full itineraries or unconstrained demand. No revenue/profit data.'),('Consumers','Network planning: route/month view. CX: seasonality context. BI: governed KPI semantic model. Proposed owner roles only.'),('Freshness','Frozen portfolio snapshot retrieved 7 December 2026. Proposed monthly refresh after publisher release, with revision-aware reprocessing.'),('Scenario','CapacityScenario is disconnected and hypothetical; passenger volumes are held fixed. No experimental or forecasting result.'),('Validation','Local checks and reconciliations passed; cloud deployment, connector execution and Desktop validation pending.')]}

def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'airline-portfolio/'+s))
def tq(s):return "'"+s.replace("'","''")+"'"
def create_project(p):
    folder=ROOT/PROJECTS[p-1]; model=folder/'Model.SemanticModel';definition=model/'definition'; (definition/'tables').mkdir(parents=True,exist_ok=True)
    for d in ['queries','sql','docs','validation','scripts']:(folder/d).mkdir(exist_ok=True)
    notes=pd.DataFrame(NOTES[p],columns=['Topic','Detail']);notes.to_csv(folder/'data/model/ReportNotes.csv',index=False);notes.to_parquet(folder/'data/model/ReportNotes.parquet',index=False)
    S[str(p)]['ReportNotes']={'rows':len(notes),'key':'Topic','grain':'One report methodology or catalogue note','columns':[{'name':'Topic','type':'string','nulls':0},{'name':'Detail','type':'string','nulls':0}],'csv_bytes':(folder/'data/model/ReportNotes.csv').stat().st_size}
    tables=S[str(p)]
    (model/'definition.pbism').write_text(json.dumps({'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json','version':'4.0','settings':{'qnaEnabled':False}},indent=2))
    (definition/'database.tmdl').write_text('database Portfolio_'+str(p)+'\n\tcompatibilityLevel: 1601\n')
    (model/'.platform').write_text(json.dumps({'$schema':'https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json','metadata':{'type':'SemanticModel','displayName':PROJECTS[p-1]},'config':{'version':'2.0','logicalId':uid(str(p)+'/semantic-model')}},indent=2))
    (definition/'model.tmdl').write_text('model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n'+''.join('\tref table '+t+'\n' for t in tables)+'\n\tref expression DataRoot\n')
    param='"" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    (definition/'expressions.tmdl').write_text('expression DataRoot = '+param+'\n\tlineageTag: '+uid(str(p)+'/DataRoot')+'\n')
    (folder/'queries/DataRoot.m').write_text('// Set to the extracted portfolio root before refresh. No credentials.\n'+param+'\n')
    m_types={'string':'type text','int64':'Int64.Type','double':'type number','dateTime':'type date','boolean':'type logical'}
    for name,schema in tables.items():
        relative=PROJECTS[p-1]+'/data/model/'+name+'.csv'
        typed=', '.join('{"'+c['name']+'", '+m_types[c['type']]+'}' for c in schema['columns'])
        mquery='let\n    Root = if Text.Trim(DataRoot) = "" then error "Set the DataRoot parameter to the extracted portfolio folder before refreshing." else Text.TrimEnd(DataRoot, {"/", "\\"}),\n    Source = Csv.Document(File.Contents(Root & "/'+relative+'"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),\n    Typed = Table.TransformColumnTypes(Nulls, {'+typed+'}, "en-US")\nin\n    Typed'
        (folder/'queries'/f'{name}.m').write_text(mquery+'\n')
        lines=['table '+name,'\tlineageTag: '+uid(str(p)+'/'+name)]
        if name=='DimDate':lines+=['\tdataCategory: Time']
        lines+=['']
        for col in schema['columns']:
            cn=col['name'];lines+=['\tcolumn '+tq(cn),'\t\tdataType: '+col['type'],'\t\tlineageTag: '+uid(str(p)+'/'+name+'/'+cn),'\t\tsummarizeBy: none','\t\tsourceColumn: '+cn]
            if schema['key']==cn:lines+=['\t\tisKey']
            if cn.endswith('ID') or cn.endswith('Key'):lines+=['\t\tisHidden']
            if col['type']=='dateTime':lines+=['\t\tformatString: yyyy-mm-dd']
            if cn=='MonthName':lines+=['\t\tsortByColumn: MonthNumber']
            if cn=='ArrivalBand':lines+=['\t\tsortByColumn: ArrivalBandSort']
            if name=='DimQuestion' and cn=='Question':lines+=['\t\tsortByColumn: SortOrder']
            if name=='DimRespondent' and cn=='Frequency':lines+=['\t\tsortByColumn: FrequencyCode']
            lines+=['']
        if name==('FactRating' if p==1 else 'FactFlight' if p==2 else 'FactSegment'):
            for measure in MEASURES[p]:
                lines+=['\t/// '+measure['description'],'\tmeasure '+tq(measure['name'])+' = '+measure['expression'],'\t\tlineageTag: '+uid(str(p)+'/measure/'+measure['name']),'\t\tdisplayFolder: '+measure['displayFolder']]
                if measure['formatString']:lines+=['\t\tformatString: '+measure['formatString']]
                lines+=['']
        lines+=['\tpartition '+name+' = m','\t\tmode: import','\t\tsource =']+['\t\t\t'+line for line in mquery.splitlines()]+['']
        (definition/'tables'/f'{name}.tmdl').write_text('\n'.join(lines))
    reltext=[]
    for a,ac,b,bc in REL[p]:
        reltext+=['relationship '+uid(str(p)+'/'+a+ac+b+bc),'\tfromColumn: '+a+'.'+tq(ac),'\ttoColumn: '+b+'.'+tq(bc),'\tfromCardinality: many','\ttoCardinality: one','\tcrossFilteringBehavior: oneDirection','']
    (definition/'relationships.tmdl').write_text('\n'.join(reltext))
    # Demonstration only: no service role memberships and no claim of deployed security.
    if p==2:
        (definition/'roles').mkdir(exist_ok=True)
        (definition/'roles/SFO_Origin_Example.tmdl').write_text('role SFO_Origin_Example\n\tmodelPermission: read\n\n\ttablePermission DimOrigin = DimOrigin[Airport] = "SFO"\n')
        with (definition/'model.tmdl').open('a') as out:out.write('\tref role SFO_Origin_Example\n')
    pd.DataFrame(MEASURES[p]).to_csv(folder/'docs/KPI_Dictionary.csv',index=False)
    fact='FactRating' if p==1 else 'FactFlight' if p==2 else 'FactSegment'
    (folder/'queries/Measures.dax').write_text('// Reference definitions. Measures are already in the TMDL model.\n\n'+'\n\n'.join('// '+x['description']+'\n'+x['name']+' = '+x['expression'] for x in MEASURES[p]))
    names={1:['Respondents','Overall valid respondents','Overall coverage','Overall rating','Overall top two box','Recommendation valid respondents','Weighted NPS'],2:['Scheduled flights','Eligible arrivals','On time arrivals','On time arrival rate','Cancelled flights','Cancellation rate','Diverted flights','Diversion rate'],3:['Passenger segments','Available seats','Departures performed','Seat utilization','Distance weighted load factor','Source segment rows']}[p]
    tests=[x for n in names for x in MEASURES[p] if x['name']==n]
    (folder/'queries/Desktop_Reconciliation.dax').write_text('// Run in Power BI Desktop DAX query view after refresh; compare validation reports.\nEVALUATE\nROW(\n'+',\n'.join('    "'+x['name']+'", ['+x['name']+']' for x in tests)+'\n)\n')
    contract={'version':'1.0.0','status':'Local data product; Desktop validation pending','owner_roles':{'business':'Portfolio author / intended analytical consumer','technical':'Portfolio author','steward':'Portfolio author; source publisher retains upstream stewardship'},'refresh':'Frozen 2026-12-07 snapshot; proposal: monthly for BTS, immutable historical SFO','tables':tables,'relationships':[{'many_table':a,'many_column':ac,'one_table':b,'one_column':bc,'direction':'one to many only'} for a,ac,b,bc in REL[p]],'rules':['Keys must be present and unique at declared grain','Foreign keys must resolve to the corresponding dimension','No unexplained row removal or duplication','Raw observation coverage must agree with the scope manifest'],'execution':{'Python':'executed','Power_Query':'authored; Desktop execution pending','DAX':'authored; engine execution pending','BigQuery':'authored; cloud execution pending','Alteryx':'implementation guide; execution pending'}}
    (folder/'docs/Data_Contract.json').write_text(json.dumps(contract,indent=2))
    diagram='```mermaid\nflowchart TD\n'+''.join('    '+b+'["'+b+' · one"] -->|"'+bc+' to '+ac+'"| '+a+'["'+a+' · many"]\n' for a,ac,b,bc in REL[p])+'```\n\nAll relationships are active, many-to-one and single direction from dimension to fact. The flight-cause extension receives filters through FactFlight. Disconnected ReportNotes and CapacityScenario have no relationships.\n'
    (folder/'docs/Model_Diagram.md').write_text(diagram)
    return contract

if __name__=='__main__':
    raise SystemExit('Use python rebuild.py for this standalone repository.')
