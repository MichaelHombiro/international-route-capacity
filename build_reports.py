"""Generate native PBIR visuals using Microsoft's documented report schemas.
These files require Power BI Desktop to execute DAX/M and validate rendering.
"""
from pathlib import Path
import json,uuid,shutil
ROOT=Path(__file__).resolve().parent
PROJECTS=['01_Airport_Passenger_Experience','02_Flight_Reliability_and_Disruption','03_International_Route_Demand_and_Capacity']
SC='https://developer.microsoft.com/json-schemas/fabric/'
VS=SC+'item/report/definition/visualContainer/2.9.0/schema.json'
PS=SC+'item/report/definition/page/2.1.0/schema.json'
BURG='#6B1738';INK='#24262B';MUTED='#626976';BG='#F6F4F5';TEAL='#2D7065'
def id(s):return uuid.uuid5(uuid.NAMESPACE_URL,'portfolio/report/'+s).hex[:20]
def dump(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def lit(v):
    s='true' if v is True else 'false' if v is False else str(v)+'D' if isinstance(v,(int,float)) else "'"+str(v).replace("'","''")+"'"
    return {'expr':{'Literal':{'Value':s}}}
def fill(c):return {'solid':{'color':lit(c)}}
def field(t,c,measure=False,alias=None):return {('Measure' if measure else 'Column'):{'Expression':{'SourceRef':{'Source':alias} if alias else {'Entity':t}},'Property':c}}
def projection(t,c,measure=False):return {'field':field(t,c,measure),'queryRef':t+'.'+c,'nativeQueryRef':c}
def obj(**props):return [{'properties':props}]

class Report:
    def __init__(self,p,title,source):
        self.p=p;self.base=ROOT/PROJECTS[p-1];self.report=self.base/'Report.Report';self.defn=self.report/'definition';self.pages=[];self.title=title;self.source=source;self.measuretable={1:'FactRating',2:'FactFlight',3:'FactSegment'}[p];self.index=0
        if self.report.exists():shutil.rmtree(self.report)
        dump(self.base/(PROJECTS[p-1]+'.pbip'),{'$schema':SC+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'Report.Report'}}],'settings':{'enableAutoRecovery':True}})
        dump(self.report/'definition.pbir',{'$schema':SC+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../Model.SemanticModel'}}})
        dump(self.report/'.platform',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json','metadata':{'type':'Report','displayName':title},'config':{'version':'2.0','logicalId':str(uuid.uuid5(uuid.NAMESPACE_URL,'portfolio-report-'+str(p)))}})
        dump(self.defn/'version.json',{'$schema':SC+'item/report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
        theme={'name':'PortfolioTheme.json','dataColors':[BURG,TEAL,'#AB7891','#7A8799','#BF9B49','#47617E'],'background':'#FFFFFF','foreground':INK,'tableAccent':BURG,
          'textClasses':{'title':{'fontFace':'Segoe UI','fontSize':13,'color':INK},'header':{'fontFace':'Segoe UI','fontSize':12,'color':INK},'label':{'fontFace':'Segoe UI','fontSize':11,'color':INK},'callout':{'fontFace':'Segoe UI','fontSize':28,'color':BURG}},
          'visualStyles':{'*':{'*':{'background':[{'show':True,'color':{'solid':{'color':'#FFFFFF'}},'transparency':0}],'border':[{'show':False}],'visualHeader':[{'show':True}]}}}}
        dump(self.report/'StaticResources/RegisteredResources/PortfolioTheme.json',theme)
        dump(self.defn/'report.json',{'$schema':SC+'item/report/definition/report/3.3.0/schema.json','themeCollection':{'customTheme':{'name':'PortfolioTheme.json','reportVersionAtImport':{'visual':'2.9.0','report':'3.3.0','page':'2.1.0'},'type':'RegisteredResources'}},'resourcePackages':[{'name':'RegisteredResources','type':'RegisteredResources','items':[{'name':'PortfolioTheme.json','path':'PortfolioTheme.json','type':'CustomTheme'}]}],'settings':{'useStylableVisualContainerHeader':True,'exportDataMode':'AllowSummarized','defaultDrillFilterOtherVisuals':True,'allowChangeFilterTypes':True,'useEnhancedTooltips':True,'useDefaultAggregateDisplayName':True}})
    def page(self,name,subtitle,hidden=False):
        self.pg={'$schema':PS,'name':id(str(self.p)+'/'+name),'displayName':name,'displayOption':'FitToPage','width':1280,'height':820,'objects':{'background':obj(color=fill(BG),transparency=lit(0))}}
        if hidden:self.pg['visibility']='HiddenInViewMode'
        self.pages.append(self.pg);self.path=self.defn/'pages'/self.pg['name'];self.index=0
        self.text(self.title+'  /  '+name,24,14,1232,44,26,BURG)
        self.text(subtitle,24,61,1232,30,14,MUTED)
        self.text(self.source+'  |  Independent portfolio study · retrieved 7 Dec 2026',24,794,1232,22,11,MUTED)
        return self.pg
    def visual(self,typ,x,y,w,h,title=None,roles=None,objects=None,vco=None):
        self.index+=1;vid=id(str(self.p)+'/'+self.pg['name']+'/'+str(self.index))
        vc={'background':obj(show=lit(True),color=fill('#FFFFFF'),transparency=lit(0)),'border':obj(show=lit(False)),'padding':obj(top=lit(8),bottom=lit(8),left=lit(10),right=lit(10)),'general':obj(altText=lit(title or typ))}
        if title:vc['title']=obj(show=lit(True),text=lit(title),fontColor=fill(INK),fontSize=lit(13))
        if vco:vc.update(vco)
        visual={'visualType':typ,'visualContainerObjects':vc,'drillFilterOtherVisuals':True}
        if roles:visual['query']={'queryState':{k:{'projections':v} for k,v in roles.items()}}
        if objects:visual['objects']=objects
        out={'$schema':VS,'name':vid,'position':{'x':x,'y':y,'z':self.index*1000,'width':w,'height':h,'tabOrder':self.index*1000},'visual':visual}
        self.last=out;self.lastpath=self.path/'visuals'/vid/'visual.json';dump(self.lastpath,out);return out
    def text(self,text,x,y,w,h,size=15,color=INK):
        pars=[{'textRuns':[{'value':s,'textStyle':{'fontFamily':'Segoe UI','fontSize':str(size)+'px','color':color}}]} for s in text.split('\n')]
        return self.visual('textbox',x,y,w,h,objects={'general':obj(paragraphs=pars)},vco={'background':obj(show=lit(False)),'padding':obj(top=lit(0),bottom=lit(0),left=lit(0),right=lit(0))})
    def button(self,label,x,y,w=155,kind='ClearAllSlicers',target=None):
        props={'show':lit(True),'type':lit(kind),'tooltip':lit('Clear this page\'s slicers' if kind=='ClearAllSlicers' else label)}
        if target:props['navigationSection']=lit(target)
        return self.visual('actionButton',x,y,w,36,objects={'text':[{'properties':{'show':lit(True)}},{'properties':{'text':lit(label),'fontSize':lit(11),'fontColor':fill('#FFFFFF'),'horizontalAlignment':lit('center')},'selector':{'id':'default'}}],'fill':[{'properties':{'show':lit(True)}},{'properties':{'fillColor':fill(BURG)},'selector':{'id':'default'}}],'outline':obj(show=lit(False)),'icon':obj(show=lit(False))},vco={'visualLink':[{'properties':props}],'background':obj(show=lit(False))})
    def slicers(self,fields):
        width=(1048-16*(len(fields)-1))/len(fields)
        for n,(t,c,label) in enumerate(fields):
            self.visual('slicer',24+n*(width+16),104,width,80,roles={'Values':[projection(t,c)]},objects={'data':obj(mode=lit('Dropdown')),'header':obj(show=lit(True),text=lit(label))})
        self.button('Clear slicers',1090,126,166)
    def cards(self,measures):
        width=(1232-18*(len(measures)-1))/len(measures)
        for i,name in enumerate(measures):
            self.visual('card',24+i*(width+18),200,width,94,roles={'Values':[projection(self.measuretable,name,True)]},objects={'labels':obj(fontSize=lit(27),color=fill(BURG),labelDisplayUnits=lit(0)),'categoryLabels':obj(show=lit(True),fontSize=lit(11),color=fill(MUTED))})
    def chart(self,typ,title,t,c,measures,x,y,w,h,tooltips=None,dynamic=None):
        roles={'Category':[projection(t,c)],'Y':[projection(self.measuretable,m,True) for m in measures]}
        if tooltips:roles['Tooltips']=[projection(self.measuretable,m,True) for m in tooltips]
        objects={'categoryAxis':obj(show=lit(True),fontSize=lit(10)),'valueAxis':obj(show=lit(True),gridlineShow=lit(False),showAxisTitle=lit(False)),'legend':obj(show=lit(len(measures)>1))}
        if typ!='lineChart':objects['labels']=obj(show=lit(True),fontSize=lit(10))
        v=self.visual(typ,x,y,w,h,title,roles,objects,vco={'visualTooltip':obj(show=lit(True))})
        if dynamic:v['visual']['visualContainerObjects']['title'][0]['properties']['text']={'expr':field(self.measuretable,dynamic,True)}
        dump(self.lastpath,v);return v
    def table(self,title,fields,x,y,w,h,rows=None,columns=None,heat=False):
        roles={'Values':[projection(*f) for f in fields]}
        if rows:roles['Rows']=[projection(*r) for r in rows]
        if columns:roles['Columns']=[projection(*r) for r in columns]
        objects={'columnHeaders':obj(autoSizeColumnWidth=lit(True),columnAdjustment=lit('growToFit'),fontSize=lit(11)),'values':obj(fontSize=lit(11),wordWrap=lit(True),backColorPrimary=fill('#FFFFFF'),backColorSecondary=fill('#F7F3F5')),'grid':obj(gridVertical=lit(False),gridHorizontal=lit(False),rowPadding=lit(5))}
        if heat:objects['values'].append({'properties':{'backColor':{'solid':{'color':{'expr':field(self.measuretable,'Heatmap colour',True)}}}},'selector':{'data':[{'dataViewWildcard':{'matchingOption':1}}],'metadata':self.measuretable+'.Top two box'}})
        return self.visual('pivotTable' if rows else 'tableEx',x,y,w,h,title,roles,objects)
    def filter(self,t,c,values,on=None):
        target=on if on is not None else self.pg
        exprs=[field(t,c,alias='s')];vs=[[lit(v)['expr']] for v in values]
        item={'name':'Filter'+id(str(self.p)+self.pg['name']+t+c+str(values)+str(self.index)), 'field':field(t,c),'type':'Categorical','filter':{'Version':2,'From':[{'Name':'s','Entity':t,'Type':0}],'Where':[{'Condition':{'In':{'Expressions':exprs,'Values':vs}}}]},'howCreated':'User'}
        target.setdefault('filterConfig',{'filters':[]})['filters'].append(item)
        if on is not None:dump(self.lastpath,target)
    def finish(self):
        visible=[p for p in self.pages if 'visibility' not in p]
        for page in self.pages:
            self.pg=page;self.path=self.defn/'pages'/page['name'];self.index=90
            for i,target in enumerate(visible):self.button(target['displayName'],24+i*245,747,229,'PageNavigation',target['name'])
            dump(self.path/'page.json',page)
        dump(self.defn/'pages/pages.json',{'$schema':SC+'item/report/definition/pagesMetadata/1.1.0/schema.json','pageOrder':[p['name'] for p in self.pages],'activePageName':self.pages[0]['name']})
        dump(self.base/'docs/Page_Catalogue.json',[{'page':p['displayName'],'page_id':p['name'],'hidden':'visibility' in p,'visuals':len(list((self.defn/'pages'/p['name']/'visuals').glob('*/visual.json')))} for p in self.pages])

def project1():
    r=Report(1,'Airport experience','DataSF · SFO 2018 customer survey')
    r.page('Executive overview','Which measured services and passenger groups warrant closer investigation?')
    r.slicers([('DimRespondent','BoardingArea','Boarding area'),('DimRespondent','PurposeGroup','Stated trip purpose'),('DimRespondent','Frequency','Flights from SFO in past year')])
    r.cards(['Respondents','Overall valid respondents','Overall rating','Overall top two box'])
    v=r.chart('clusteredBarChart','Service top-two-box share','DimQuestion','Question',['Top two box'],24,318,680,357,['Valid respondents','Valid response coverage','Sample flag']);r.filter('DimQuestion','IsTouchpoint',[1],v)
    r.table('Overall by boarding area',[('FactRating','Overall top two box',True),('FactRating','Overall valid respondents',True)],728,318,528,260,rows=[('DimRespondent','BoardingArea')])
    r.visual('card',728,590,250,85,roles={'Values':[projection('FactRating','Weighted NPS',True)]},objects={'labels':obj(fontSize=lit(25))})
    r.visual('card',996,590,260,85,roles={'Values':[projection('FactRating','Overall coverage',True)]},objects={'labels':obj(fontSize=lit(25))})
    r.text('Top two box = valid scores 4-5. NPS uses the separate 0-10 recommendation question. No causal or current-airline claim.',24,695,1232,40,14)
    r.page('Journey touchpoints','Compare like-for-like questions; hover for valid base and response coverage')
    r.slicers([('DimRespondent','PurposeGroup','Stated trip purpose'),('DimRespondent','Frequency','Travel frequency'),('DimRespondent','BoardingArea','Boarding area')])
    v=r.table('Top-two-box share by service and boarding area',[('FactRating','Top two box',True)],24,210,780,465,rows=[('DimQuestion','Question')],columns=[('DimRespondent','BoardingArea')],heat=True);r.filter('DimQuestion','IsTouchpoint',[1],v)
    v=r.table('Sample and coverage',[('DimQuestion','Question'),('FactRating','Valid respondents',True),('FactRating','Valid response coverage',True),('FactRating','Sample flag',True)],828,210,428,465);r.filter('DimQuestion','IsTouchpoint',[1],v)
    r.text('Cell bands: below 60%, 60-79.9%, 80%+; grey if n < 30. These are descriptive thresholds. Lower scores prompt investigation.',24,695,1232,42,14)
    r.page('Passenger segments','Keep question-specific denominators; multi-purpose passengers remain a distinct group')
    r.filter('DimQuestion','QuestionCode',['Q7ALL'])
    r.slicers([('DimRespondent','BoardingArea','Boarding area'),('DimRespondent','Frequency','Travel frequency')])
    r.cards(['Overall top two box','Overall valid respondents','Effective sample size','Overall coverage'])
    r.chart('clusteredBarChart','Overall rating by stated purpose','DimRespondent','PurposeGroup',['Top two box'],24,318,650,357,['Valid respondents','Sample flag'])
    r.table('Segment evidence',[('FactRating','Valid respondents',True),('FactRating','Effective sample size',True),('FactRating','Top two box',True),('FactRating','Sample flag',True)],698,318,558,357,rows=[('DimRespondent','Frequency')])
    r.text('Page scope: overall airport question Q7ALL. Low-base flags use n < 30 or Kish effective n < 30. Differences are descriptive.',24,695,1232,42,14)
    r.page('Method and quality','Definitions, provenance and limitations are part of the analytical result')
    r.table('Survey method and limitations',[('ReportNotes','Topic'),('ReportNotes','Detail')],24,110,1232,450)
    r.table('Question definitions',[('DimQuestion','Question'),('DimQuestion','QuestionGroup'),('DimQuestion','Scale')],24,580,1232,135)
    r.finish()

def project2():
    r=Report(2,'Flight reliability','BTS · 2025 reporting carrier · flights touching SFO or JFK')
    r.page('Executive reliability','On-time arrivals use eligible flights; cancellation and diversion rates use all scheduled records')
    r.slicers([('DimDate','YearMonth','Month'),('DimCarrier','Carrier','Reporting carrier'),('DimOrigin','Airport','Origin airport')])
    r.cards(['Scheduled flights','On time arrival rate','Cancellation rate','Diversion rate'])
    r.chart('lineChart','Monthly on-time rate','DimDate','YearMonth',['On time arrival rate'],24,318,750,357,['Eligible arrivals','Scheduled flights'],dynamic='Reliability title')
    r.table('Denominators and coverage',[('FactFlight','Scheduled flights',True),('FactFlight','Eligible arrivals',True),('FactFlight','On time arrivals',True),('FactFlight','Eligible arrival coverage',True)],798,318,458,230)
    r.chart('clusteredColumnChart','Monthly cancellations','DimDate','MonthName',['Cancelled flights'],798,565,458,110)
    r.text('This is a U.S. operational benchmark. Flight records do not establish affected passenger counts, missed connections or satisfaction.',24,695,1232,42,14)
    r.page('Delay patterns','Separate early arrivals, late arrivals and unknown records; reported causes cover eligible 15+ minute delays')
    r.slicers([('DimDate','YearMonth','Month'),('DimOrigin','Airport','Origin airport'),('DimCarrier','Carrier','Reporting carrier')])
    r.cards(['Mean signed arrival delay','Mean nonnegative arrival delay','P90 signed arrival delay','Cause reporting flights'])
    r.chart('clusteredBarChart','Arrival delay distribution','FactFlight','ArrivalBand',['Scheduled flights'],24,318,396,357,['Eligible arrivals'])
    r.chart('clusteredBarChart','Reported cause-minute share','FactDelayCause','DelayCause',['Cause minute share'],442,318,396,357,['Reported cause minutes'])
    r.chart('clusteredBarChart','On-time rate by scheduled local departure','FactFlight','DepartureBand',['On time arrival rate'],860,318,396,357,['Eligible arrivals','Volume flag'])
    r.text('Mean and P90 delay are minutes among eligible flights. Local departure time bands are not elapsed-flight calculations.',24,695,1232,42,14)
    r.page('Airport and routes','Compare with volume context; right-click a route to drill through to its source records')
    r.slicers([('DimDate','YearMonth','Month'),('DimOrigin','Airport','Origin'),('DimDestination','Airport','Destination')])
    r.cards(['Scheduled flights','Eligible arrivals','On time arrival rate','Cancellation rate'])
    r.table('Directional route diagnostics',[('FactFlight','Scheduled flights',True),('FactFlight','Eligible arrivals',True),('FactFlight','On time arrival rate',True),('FactFlight','Cancellation rate',True),('FactFlight','Volume flag',True)],24,318,850,357,rows=[('DimRoute','Route')])
    v=r.chart('clusteredBarChart','Hub departures only','DimOrigin','Airport',['On time arrival rate'],898,318,358,357,['Eligible arrivals','Cancellation rate']);r.filter('DimOrigin','Airport',['SFO','JFK'],v)
    r.text('Other airports are represented only for flights connected to SFO/JFK. Hub departure rates differ from all-direction scope totals.',24,695,1232,42,14)
    r.page('Method and quality','Scope and denominator checks are visible before performance conclusions are drawn')
    r.table('Methodology and source coverage',[('ReportNotes','Topic'),('ReportNotes','Detail')],24,110,1232,440)
    r.visual('card',24,575,390,110,roles={'Values':[projection('FactFlight','Missing arrival records',True)]})
    r.visual('card',440,575,390,110,roles={'Values':[projection('FactFlight','Unexpected missing arrivals',True)]})
    r.visual('card',856,575,400,110,roles={'Values':[projection('FactFlight','Eligible arrivals',True)]})
    r.page('Source records','Filter carried from the selected directional route; source file and row locate the retained official extract',True)
    fname='Filter'+id('flightdrill');r.pg['filterConfig']={'filters':[{'name':fname,'field':field('DimRoute','Route'),'type':'Categorical','howCreated':'Drillthrough'}]};r.pg['pageBinding']={'name':'Pod','type':'Drillthrough','parameters':[{'name':'Param_'+fname,'boundFilter':fname,'fieldExpr':field('DimRoute','Route')}]}
    r.button('Back',24,104,150,'Back')
    r.table('Flight records',[('FactFlight',c) for c in ['FlightDate','CarrierID','FlightNumber','CRSDepTime','ArrivalDelay','Cancelled','Diverted','SourceFile','SourceRow']],24,170,1232,520)
    r.text('SourceRow is the row number in the retained monthly extract (excluding the header), not an invented flight or passenger ID.',24,704,1232,35,14)
    r.finish()

def project3():
    r=Report(3,'International traffic','BTS · T-100 International Segment · 2023-2025 · class F, config 1/3')
    r.page('Executive view','2025 all-carrier international segments with a U.S. endpoint; passenger counts are segments, not unique travellers')
    r.filter('DimDate','Year',[2025])
    r.slicers([('DimCarrier','CarrierName','Carrier'),('DimRoute','Direction','Direction'),('DimRoute','OriginCountry','Origin country')])
    r.cards(['Passenger segments','Available seats','Departures performed','Seat utilization'])
    r.chart('lineChart','Passengers and available seats by month','DimDate','YearMonth',['Passenger segments','Available seats'],24,318,760,357,['Seat utilization','Distance weighted load factor'])
    r.table('Same-period movement',[('FactSegment','Passenger growth YoY',True),('FactSegment','Seat growth YoY',True),('FactSegment','Comparable month count',True)],808,318,448,190)
    r.table('Utilization definitions',[('FactSegment','Seat utilization',True),('FactSegment','Distance weighted load factor',True)],808,535,448,140)
    r.text('Page scope: 2025. Growth compares 2024 identical calendar months and selected geography/carrier. No revenue or profitability claim.',24,695,1232,42,14)
    r.page('Qatar-US routes','Comparison universe: Qatar Airways directional Doha-U.S. segments, within the selected months and years')
    r.filter('DimCarrier','Carrier',['QR']);r.filter('DimRoute','DohaRoute',['Doha-US'])
    r.slicers([('DimDate','Year','Year'),('DimRoute','Direction','Direction'),('DimRoute','Route','Directional route')])
    r.cards(['Passenger segments','Available seats','Seat utilization','Departures performed'])
    r.chart('lineChart','Doha-U.S. traffic and seats','DimDate','YearMonth',['Passenger segments','Available seats'],24,318,680,357,['Seat utilization'])
    r.table('Route evidence',[('FactSegment','Passenger segments',True),('FactSegment','Seat utilization',True),('FactSegment','Departures performed',True)],728,318,528,357,rows=[('DimRoute','Route')])
    r.text('This page excludes non-Doha segments and other carriers. Use Executive view for the wider source universe. No whole-network claim.',24,695,1232,42,14)
    r.page('Demand and capacity','Scenario assumptions are separate from observed traffic; changing seats does not predict demand response')
    r.slicers([('DimCarrier','CarrierName','Carrier'),('DimDate','Year','Year'),('CapacityScenario','Scenario','Hypothetical capacity change')])
    r.cards(['Passenger segments','Available seats','Scenario seats','Scenario utilization'])
    r.chart('lineChart','Observed seasonality: utilization','DimDate','MonthName',['Seat utilization'],24,318,700,357,['Passenger segments','Available seats'],dynamic='Capacity title')
    r.table('Explicit scenario assumptions',[('FactSegment','Scenario capacity change',True),('FactSegment','Scenario capacity gap',True),('FactSegment','Scenario feasibility',True)],748,318,508,205)
    r.text('Assumption: retain the observed passenger count and change seats uniformly in the selected scope. This is capacity arithmetic, not a traffic or profit forecast.',766,551,470,124,18)
    r.text('For year-over-year interpretation, choose a single year and compare matching calendar months. Scenario data is never added to observed facts.',24,695,1232,42,14)
    r.page('Catalogue and quality','Reusable data products need defined consumers, grains, ownership roles and measurable quality rules')
    r.table('Data-product catalogue and method',[('ReportNotes','Topic'),('ReportNotes','Detail')],24,110,1232,440)
    r.visual('card',24,575,390,110,roles={'Values':[projection('FactSegment','Source segment rows',True)]})
    r.visual('card',440,575,390,110,roles={'Values':[projection('FactSegment','Zero seat rows',True)]})
    r.text('Local data and SQL checks executed\nCloud, Desktop and Alteryx execution pending',878,589,360,88,17)
    r.finish()

if __name__=='__main__':
    raise SystemExit('Use python rebuild.py for this standalone repository.')
