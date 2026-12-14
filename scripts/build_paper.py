from compute_findings import *
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
from io import BytesIO
import random,re
r=json.loads((OUT/'findings.json').read_text())
df=build_metrics(pd.read_csv(ROOT/'data/employee_data.csv'))
folder=OUT/'paper_charts'
folder.mkdir(exist_ok=True)
blue,red,green='#2563B8','#C03B4C','#11836D'
charts=[]
def chart(name,title,xlabel,groups=None,metric='engagement',colors=None,labels=None):
    fig,ax=plt.subplots(figsize=(8,3.25),layout='constrained')
    ylabel='Mean engagement (0–100)'
    if groups:
        values=[v[metric] for v in groups.values()]
        bars=ax.bar(labels or list(groups),values,color=colors or blue,width=.55)
        if metric!='engagement' and metric!='EngagementIndex':
            ylabel='Employees (%)' if metric=='pct' else 'Attrition (%)'
        ax.bar_label(bars,fmt='%.2f',padding=3,fontsize=12)
        ax.set_ylim(0,max(values)*1.27)
    else:
        ax.hist(df.EngagementIndex,bins=[(i-.5)*100/12 for i in range(14)],color=blue,rwidth=.87)
        ylabel='Employees'
    ax.set(xlabel=xlabel,ylabel=ylabel)
    ax.set_title(title,loc='left',fontsize=16,weight='bold',color='#163258',pad=10)
    ax.spines[['top','right','left']].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#DEE6F0')
    path=folder/(name+'.png')
    fig.savefig(path,dpi=200)
    plt.close(fig)
    charts.append(path)
chart('distribution','How engagement scores are distributed','Engagement index (0–100)')
chart('burnout','Most employees have zero or one warning sign','Burnout category',r['burnout'],'pct',[green,blue,red])
chart('overtime','Engagement by overtime status','Reported overtime',r['OverTime'],colors=[blue,green])
chart('department','Engagement across departments','Department',r['Department'])
chart('level','Engagement across job levels','Job level',r['JobLevel'])
chart('status','Engagement by employment outcome','Employment outcome',r['status'],'EngagementIndex',[red,green])
chart('attrition','Share who left within each burnout category','Burnout category',r['burnout'],'attrition_pct',[green,blue,red])

def new():
    d=Document()
    s=d.sections[0]
    s.page_width,s.page_height=Mm(210),Mm(297)
    s.left_margin=s.right_margin=Mm(21)
    s.top_margin=s.bottom_margin=Mm(19)
    for name,size,color in [('Normal',11,'23374D'),('Heading 1',18,'10365D'),('Heading 2',13,'106D79'),('Title',26,'10365D'),('Caption',10,'2563A2')]:
        style=d.styles[name]
        style.font.name='Calibri'
        style.font.size=Pt(size)
        style.font.color.rgb=RGBColor.from_string(color)
        style.paragraph_format.line_spacing=1.15
        style.paragraph_format.space_after=Pt(6)
        style.paragraph_format.space_before=Pt(4)
    p=s.footer.paragraphs[0]
    p.alignment=2
    p.add_run('WorkPulse    /    Unified Mentor Internship      •      ')
    field=OxmlElement('w:fldSimple')
    field.set(qn('w:instr'),'PAGE')
    p._p.append(field)
    return d

d=new()
def para(s):
    for line in s.splitlines(): d.add_paragraph(line)
def head(s): d.add_heading(s,2)
def page(title):
    h=d.add_heading(title,1)
    h.paragraph_format.page_break_before=True

def table(caption,rows):
    d.add_paragraph(caption,'Caption').paragraph_format.keep_with_next=True
    t=d.add_table(rows=0,cols=len(rows[0]))
    for i,row in enumerate(rows):
        tr=t.add_row()
        tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for cell,value in zip(tr.cells,row):
            sh=OxmlElement('w:shd')
            sh.set(qn('w:fill'),'163B64' if not i else ('EAF2FA' if i%2 else 'F5F8FC'))
            cell._tc.get_or_add_tcPr().append(sh)
            p=cell.paragraphs[0]
            p.paragraph_format.space_before=p.paragraph_format.space_after=Pt(3)
            run=p.add_run(str(value))
            if not i:
                run.bold=True
                run.font.color.rgb=RGBColor.from_string('FFFFFF')

def fig(i,caption):
    if i<=7: path=str(charts[i-1])
    else:
        im=Image.open(OUT/'screenshots'/f'figure-{i}.png')
        im=im.crop((0,0,1920,1030)) if i==8 else im.crop((310,635,1910,1005))
        path=BytesIO()
        im.save(path,'PNG')
        path.seek(0)
    d.add_picture(path,width=Mm(164))
    d.paragraphs[-1].paragraph_format.keep_with_next=True
    d.add_paragraph(f'Figure {([1,3,4,2,5,6,7,8,9][i-1])}. '+caption,'Caption')

d.add_paragraph('WORKPULSE     /     EARLY-WARNING HR ANALYTICS','Heading 2').paragraph_format.space_before=Pt(112)
d.add_paragraph('Employee Engagement, Satisfaction, and Burnout Diagnostic Analysis at Palo Alto Networks','Title')
para('''Unified Mentor Internship
Submitted by: [Your Name]
14 December 2026''')
d.add_paragraph('A descriptive study using sample HR records. Palo Alto Networks is the business context. The records are not verified company data.','Caption').paragraph_format.space_before=Pt(60)
page('Abstract')
abstract='''A manager looking only at average satisfaction could miss a group reporting considerable pressure. This study examines that problem through WorkPulse, a dashboard built from 1,470 sample employee records. The analysis compares engagement, work-life balance, workload and recorded departures across roles and career stages. Palo Alto Networks provides the business context. The records do not represent verified internal company data. Mean engagement was 57.44 on a scale from 0 to 100. Among employees reporting both overtime and poor work-life balance, 33.33% had left, compared with 9.13% among those reporting neither condition. Employees reporting overtime nevertheless averaged higher engagement than their peers. The engagement measure draws on involvement and satisfaction ratings and excludes hours worked. A favourable rating can therefore coexist with pressure. Differences between departments were small, while the number of employees reporting both warning signs varied considerably. The findings support reviewing workload alongside engagement, inviting confidential feedback and checking whether scheduling changes improve recovery. The analysis describes associations in a single snapshot and makes no individual predictions.'''
para(abstract)
head('Table of contents')
sections=['Introduction','Dataset Description','Methodology','Exploratory Data Analysis and Findings','Burnout and Workload Analysis','Career-Stage Analysis','Engagement vs Attrition','Dashboard Overview','Recommendations','Limitations','Conclusion']
toc=d.add_paragraph()
field=OxmlElement('w:fldSimple')
field.set(qn('w:instr'),r' TOC \o "1-1" \h ')
field.set(qn('w:dirty'),'true')
toc._p.append(field)

def section(i): page(f'{i}   {sections[i-1]}')
section(1)
head('The management question')
para('''Palo Alto Networks is a cybersecurity company. Its business provides a useful setting for a question that arises wherever demanding work and personal commitment overlap. How should managers respond when employees say they enjoy their work but also report difficulty balancing it with life outside work? In a cybersecurity setting, an urgent customer issue may compete with planned work. An employee can value the assignment and still need time to recover. This example motivates the analysis. The supplied records contain no incident histories or company schedules.
For managers, a departure can mean transferring specialist knowledge, redistributing unfinished work and finding time to train a replacement. An employee who stays may also face sustained pressure. A retention measure alone gives little guidance about the experience of people who remain. A satisfaction average alone can conceal employees whose working arrangements deserve attention. Reading the measures together offers a way to decide which questions to ask first.''')
head('Problem statement and objectives')
para('''The practical problem is deciding where a limited amount of management attention might be useful. A team with many employees reporting pressure may require broad scheduling support. A smaller group with a higher proportion affected may warrant a focused conversation. Counting people and estimating the share within each group answer different questions. Both appear throughout this study.
The study first establishes a common definition of engagement and describes how much experiences vary across the sample. It then compares the workload indicators with reported satisfaction, examines whether career stage changes the picture and places recorded departures alongside those comparisons. Finally, it translates the results into questions that managers can explore in WorkPulse.
The intended decisions concern team practices. No measure in the file establishes that a particular person is exhausted, intends to resign or would benefit from a particular intervention. The most useful outcome of a review may be learning that employees describe a problem the available fields never recorded.''')
section(2)
para('''The supplied employee file has 1,470 rows and 31 fields. Each row is treated as an employee observation. No missing values were found in the raw file. All ratings used in the indicators fell within the permitted range. Completeness makes it possible to use a common denominator for the headline measures. It tells us little about who was invited to respond or how accurately the answers represent everyday conditions.''')
table('Table 1. Original fields grouped by analytical purpose',[
['Category','Fields in the supplied file'],['Personal background','Age, gender, marital status, education, education field'],['Work setting','Department, job role, job level, business travel, distance from home, overtime'],['Employee ratings','Job involvement, job satisfaction, environment satisfaction, relationship satisfaction, work-life balance'],['Pay and performance','Daily rate, hourly rate, monthly income, monthly rate, percent salary hike, performance rating, stock option level'],['Career history','Companies worked for, total working years, training times last year, years at company, years in current role, years since last promotion, years with current manager'],['Outcome','Attrition']])
head('Scope and provenance')
para('''This is a sample HR dataset and is not verified internal Palo Alto Networks data. Occupational labels such as Healthcare Representative illustrate why the role names cannot be interpreted as the company’s staffing structure. The analysis uses the original labels throughout.
Research & Development accounts for 961 observations, Sales for 446 and Human Resources for 63. This imbalance matters when reading the workforce average. Each employee contributes equally, so the largest department has the strongest influence. An average that gave each department equal weight would answer a different question.
The file identifies 237 departures and 1,233 employees who stayed. The proportion recorded as having left is 16.12%. The file supplies no common observation period from which an annual departure rate could be estimated.''')
section(3)
para('''Python and pandas read the original CSV and apply the same build_metrics function used by WorkPulse. The script saves unrounded group results in JSON. Matplotlib produces the paper figures, while Streamlit and Plotly present the interactive dashboard. The calculations use employee records before any display rounding. Each reported KPI is the arithmetic mean of individual scores in the selected group.''')
head('Validation and scaling')
para('''Attrition maps Yes to 1 and No to 0. The routine converts ratings to numeric values, treats entries outside 1 through 4 as missing and fills gaps with the valid median for that field. No rating needed replacement in this sample. For involvement, job satisfaction, environment satisfaction and relationship satisfaction, define x = (rating − 1) / 3. Each x ranges from 0 to 1. Equal spacing between response options is an analytical assumption.''')
head('Employee measures')
para('''Engagement Index = 100 × mean(x). All four dimensions carry equal weight. The default alert includes scores strictly below 50. A score at the threshold stays outside the alert list.
Satisfaction Stability = 100 × (1 − population SD(x) / 0.5). The standard deviation uses the number of ratings as its divisor. Identical low ratings and identical high ratings both yield maximum stability. This measure describes agreement across dimensions at the time of observation.
Work-Life Balance Index = validated WorkLifeBalance rating. The original 1 to 4 scale is retained, with higher values indicating better balance.
Burnout Score = O + L. O equals 1 for reported overtime and 0 otherwise. L equals 1 when work-life balance is at most 2 and 0 otherwise. Scores of 0, 1 and 2 map to Low, Medium and High. High therefore requires both indicators.
Workload Stress = 100 × ((T / 2) + O) / 2. Travel score T is 0 for no travel, 1 for rare travel and 2 for frequent travel. The routine assigns unmatched categories 0. Travel and overtime contribute equally at their maximum settings.''')
head('Comparisons')
para('''Group percentages use the headcount within that group. Pearson correlations describe linear association across employee records. These exploratory comparisons use no adjustment for differences in role mix and no prediction model.''')
section(4)
para('''The distribution gives a useful check on the average. Of 1,470 employees, 434 scored below the default engagement threshold. Because the index combines a small set of ordinal ratings, scores occur at discrete intervals. A bar represents a group of possible responses with the same total. It cannot tell us which aspect of work received a low rating.''')
fig(1,'Employee counts at each attainable engagement score.')
table('Table 2. Workforce averages before filtering', [['Measure','Sample mean','Possible range'],['Engagement','57.44','0–100'],['Burnout score','0.57','0–2'],['Work-life balance','2.76','1–4'],['Satisfaction stability','45.25','0–100'],['Workload stress','41.31','0–100']])
para('''A manager interpreting the stability average of 45.25 should inspect the underlying dimensions. An employee might report strong relationships and poor working conditions. Another might give similar ratings across the board. Asking which part of work needs attention is more informative than asking employees to improve their overall score.''')
page('4.1   Department and role comparisons')
fig(4,'Department averages use the original employee labels.')
para('''Research & Development and Human Resources both round to 57.67. Sales averages 56.89. These results provide little basis for singling out a department on satisfaction alone. Department size and the distribution of warning signs give managers additional information when planning support.''')
table('Table 3. Roles at the upper and lower ends of engagement', [['Role','Employees','Engagement','High share']]+[[name,str(r['JobRole'][name]['n']),format(r['JobRole'][name]['engagement'],'.2f'),format(r['JobRole'][name]['high_pct'],'.2f')+'%'] for name in r['role_rankings']['engagement']['top']+r['role_rankings']['engagement']['bottom']])
para('''Managers had the highest average engagement at 58.82. Research Directors had the lowest at 55.52. A useful exception to a simple reading of the rankings is the Research Scientist group. Its engagement average of 58.36 sits near the upper end, yet it also has the largest share reporting both warning signs. The role comparison suggests a reason to include scheduling questions even in conversations with relatively satisfied teams.
The same employee contributes to both a department and a role. Adding the affected employees from those lists would count some people twice. Managers can use the intersection of the filters to understand where the lists overlap.''')
section(5)
fig(2,'Percentage of the sample in each screening category.')
para('''The Low group contains 756 employees, or 51.43% of the sample. Medium contains 588 employees, or 40.00%. High contains 126 employees, or 8.57%. The Medium group includes different working situations. Overtime with favourable balance and poor balance without overtime receive the same score. A manager needs to establish which condition applies before discussing a response.
Research & Development has 85 employees in High, compared with 39 in Sales and 2 in Human Resources. The corresponding shares are 8.84%, 8.74% and 3.17%. The first two departments have similar proportions despite very different counts. The small number of observations in Human Resources makes its percentage particularly sensitive to individual records.''')
head('Where a review could start')
para('''Among Research Scientists, 32 of 292 employees met both conditions, a share of 10.96%. Laboratory Technicians followed at 9.27% with 24 of 259 employees. Sales Executives recorded 8.90% with 29 of 326. These figures suggest checking how teams share additional assignments and how easily staff can request cover. They provide no evidence about which practice, if any, accounts for the differences.
Workload stress shares the overtime input with the burnout score. Agreement between these indicators is partly built into their definitions. Independent information about staffing, recovery and employee preferences would make a follow-up review more informative.''')
page('5.1   Overtime, travel and commuting')
fig(3,'Engagement averages for employees with and without overtime.')
para('''The 416 employees reporting overtime averaged 59.48 on engagement. The 1,054 without overtime averaged 56.63. This counterintuitive result does not prove overtime is harmless. The engagement index measures involvement and satisfaction ratings. Overtime is absent from its formula. People can enjoy a challenging assignment while struggling to recover between shifts.
Among those reporting overtime, 30.29% also reported low balance. The absence of High classifications among employees without overtime follows directly from the rule. It cannot establish that everyone working regular hours has adequate support. Differences in role mix or employee choice could help explain the engagement comparison, but the file cannot distinguish these explanations.''')
head('Travel frequency and distance')
para('''Average engagement was 57.83 for employees who did not travel, 57.15 for those who travelled rarely and 58.30 for frequent travellers. Travel frequency alone says little about predictability. A planned visit and a last-minute trip may be equally frequent yet impose different demands on personal time.
The short commute group, with distance at most 5, averaged 57.38. The middle band from 6 through 15 averaged 57.27. The long band above 15 averaged 57.80. Distance units are unspecified. The long group had a High share of 10.03%. A conversation about travel time and flexibility could reveal constraints that distance alone misses.''')
section(6)
fig(5,'Mean engagement by recorded job level.')
para('''Levels 1 and 2 both averaged 57.52 after rounding. Level 3 recorded 55.81, level 4 recorded 59.43 and level 5 recorded 58.21. The pattern does not rise steadily with seniority. The level 4 average comes from 106 observations, compared with 543 at level 1. The composition of jobs may differ across levels. These comparisons do not follow employees as they advance.''')
head('Promotion history')
para('''WorkPulse groups employees with at least 3 years since their last promotion under the label Stagnant. The 373 employees in that group averaged 57.73, compared with 57.34 among the 1,097 in the recently promoted category. A short interval may also reflect limited time at the organisation. The file cannot establish whether a particular employee expected a promotion or preferred to remain in the current role.
The Pearson correlation between engagement and years since last promotion was 0.0082. The corresponding correlation with years at the company was 0.0015. Engagement and work-life balance had a correlation of 0.0096. All are close to zero. There is little evidence of a simple linear relationship across the full sample. Opposing patterns within different occupations could still be present.
Managers can ask what progression would mean to employees in their current roles. Greater autonomy, access to training and a move into management are different possibilities. A useful review would record which opportunities employees want and whether they can access them.''')
section(7)
fig(6,'Average engagement by recorded attrition status.')
table('Table 4. Group averages by recorded outcome', [['Measure','Stayed','Left'],['Employees','1,233','237'],['Engagement','58.79','50.42'],['Burnout score','0.51','0.89'],['Work-life balance','2.78','2.66'],['Workload stress','38.14','57.81']])
para('''Employees who left reported lower engagement and higher workload stress on average. Their balance ratings were also somewhat lower. The direction of the comparisons warrants asking about workload in exit conversations. The data do not show when employees completed the ratings relative to a decision to leave.
People can leave for reasons the file never records, including a move or a different career opportunity. An employee who stays may also be dissatisfied. Group averages cannot distinguish those situations. WorkPulse uses the departure field only to describe how experiences differed across recorded outcomes.''')
page('7.1   Departures within burnout groups')
fig(7,'Departures divided by the number of employees in each category.')
para('''The Low group recorded 69 departures among 756 employees, or 9.13%. The Medium group recorded 126 among 588, or 21.43%. In High, 42 of 126 had left, or 33.33%. Higher screening categories were associated with a larger share of recorded departures.
The largest number of departures occurred in Medium even though High had the largest percentage. This distinction changes the scope of a management response. Restricting follow-up to employees reporting both conditions would overlook many departures associated with a single warning sign. A broad discussion of workload can complement more focused reviews of teams reporting both conditions.''')
head('Reading the evidence responsibly')
para('''The category comparison combines overtime and balance in a single rule. It cannot tell us whether overtime, poor balance or an unmeasured feature of the job accounts for the observed differences. The data also lack the timing needed to establish which experience came first. A manager should avoid assigning individual exit probabilities from these percentages.
A useful next step would be to record a consistent observation period for workload and collect follow-up feedback before examining later departures. Any comparison should document changes in staffing and the mix of roles. Those details would help distinguish a shift in employee experience from a change in who responded.''')
section(8)
para('Live dashboard: LIVE_APP_LINK_HERE')
fig(8,'WorkPulse Overview with the original sample and sidebar controls.')
para('''Overview shows the workforce count, engagement and workload measures, warning signs and suggested actions for the current selection. Engagement Health shows the average against the alert cut-off, the score distribution and four rating distributions. It also compares department rating profiles.
Burnout shows risk shares, department averages and high-risk groups by role and department. Its heatmap counts employees by overtime and work-life balance. Roles & Career compares engagement by role, level, tenure, time in role and promotion history. Deep Dive has three charts comparing average engagement by overtime, business travel and commute distance.''')
fig(9,'WorkPulse Overview detail showing signals and suggested actions.')
para('''Manager Actions lists employees below the cut-off, offers a CSV download and ranks department and role groups for follow-up. Attrition compares engagement and burnout for employees who stayed and left. Methodology explains formulas, thresholds and data checks.''')
section(9)
head('Review coverage in the largest teams')
para('''Research & Development has 85 High records and Sales has 39. Ask scheduling leads to identify recurring gaps in cover and review how frequently the same people absorb extra assignments. Compare the share reporting poor balance before and after any change, keeping the department definition consistent.''')
head('Ask about recovery separately')
para('''Overtime employees averaged 59.48 on engagement, yet 30.29% reported poor balance. Include a confidential question about recovery after periods of additional work. Give employees a way to request a change in timing or cover. Review whether staff feel able to use that option.''')
head('Investigate the experience of Research Scientists')
para('''The High share among Research Scientists was 10.96%. Invite the group to discuss deadlines, handovers and interruptions. Ask staff which recurring tasks could move when urgent requests arrive. Agree on a change with the team and report back on how it worked.''')
head('Check access to development')
para('''The engagement gap was small at 1.71 points (55.81 for Level 3 versus 57.52 for levels 1 and 2 combined). This recommendation is exploratory. Ask employees at that level how they learn about development opportunities and what prevents them from participating. Compare their answers across job roles before proposing changes to promotion policy.''')
head('Include the Medium group in retention reviews')
para('''The Medium group accounted for 126 departures. Ask HR to separate employees reporting only overtime from those reporting only poor balance. Compare voluntary feedback from each group with themes in exit interviews. Track whether the concerns employees identify are addressed at the next review.''')
section(10)
para('''The sample does not establish conditions at Palo Alto Networks. The timing of ratings and departures is unknown. No common time window, repeated observations or documented sampling method is available. Small groups can move substantially when only a few records change. The rankings describe this file and may change with a different workforce.
The indicators simplify personal experiences. A yes or no overtime field does not measure duration, choice or compensation. The balance rating cannot distinguish a temporary scheduling problem from a persistent one. The burnout category is a screening rule with no clinical interpretation. Its overlap with workload stress limits what can be inferred from comparing the measures.
Equal weights make the engagement calculation transparent but may miss what employees value most. Correlations can obscure differences within occupations. The study does not adjust for alternative explanations such as pay, job responsibilities or career opportunities. These constraints make employee feedback essential before choosing a response.''')
d.add_heading('11   Conclusion',1)
para('''The strongest practical lesson is that enjoyment of work and difficulty recovering can coexist. The sample shows higher engagement among employees reporting overtime alongside a greater share of departures among employees with both warning signs. WorkPulse helps managers see those patterns together and identify where a conversation could be useful.
A sensible starting point is to check staffing coverage where many employees report pressure and examine working arrangements where a large share of a role is affected. Managers can then use employee feedback to choose a change, document what they tried and compare subsequent observations using the same definitions.''')
d.add_heading('References',1)
para('''HR Employee Attrition. Sample dataset supplied with the Unified Mentor internship project. Local source file, data/employee_data.csv.
Palo Alto Networks. Company overview. https://www.paloaltonetworks.com/''')
paper=OUT/'Research_Paper_Employee_Engagement_Burnout.docx'
d.save(paper)
d=new()
d.add_paragraph('WorkPulse    /    Executive summary','Heading 1')
para('''A team can report high satisfaction while struggling with workload. This review of 1,470 sample records helps managers decide where to ask about recovery and staffing. The data are not verified Palo Alto Networks records.''')
head('What stands out')
para('''Engagement averaged 57.44 out of 100. 434 employees scored below 50 out of 100 on engagement.
126 employees (8.57%) reported both overtime and poor work-life balance. These are warning signs, not a diagnosis.
The share who left was 33.33% among employees with both signs, 21.43% with one and 9.13% with neither. These figures do not explain why people left.
Overtime employees averaged 59.48 on engagement versus 56.63 for others. This does not prove overtime is harmless. The score measures satisfaction and involvement and excludes overtime.''')
head('Where to focus')
para('''Research & Development had 85 employees with both warning signs and Sales had 39. Their shares were similar at 8.84% and 8.74%. The highest shares by role were among Research Scientists (10.96%), Laboratory Technicians (9.27%) and Sales Executives (8.90%).''')
head('Recommended actions')
para('''Review recurring staffing gaps in Research & Development and Sales. Agree on who can cover urgent work when teams are stretched.
Ask staff in the highlighted roles about recovery time in confidence. Use their feedback to adjust schedules and review the results.
Include employees reporting a single warning sign in follow-up conversations. This group recorded 126 departures, the largest count.''')
d.add_paragraph('Use WorkPulse to compare teams and plan follow-up.','Heading 2')
para('Live dashboard: LIVE_APP_LINK_HERE')
summary=OUT/'Executive_Summary.docx'
d.save(summary)
for path in [paper,summary]:
    doc=Document(path)
    body=' '.join(p.text for p in doc.paragraphs)+' '+' '.join(c.text for t in doc.tables for row in t.rows for c in row.cells)
    print(path,len(body.split()),len(doc.inline_shapes),len(abstract.split()))
    clean=body.replace('[Your Name]','').replace('LIVE_APP_LINK_HERE','')
    assert not re.search(r'\[.*?\]|TODO|TBD|PLACEHOLDER|INSERT HERE|_HERE',clean,re.I)
    if path==paper:
        def floats(x):
            if isinstance(x,dict):
                for v in x.values(): yield from floats(v)
            elif isinstance(x,float): yield x
        junior = df.loc[df.JobLevel.isin([1, 2]), 'EngagementIndex'].mean()
        third = df.loc[df.JobLevel.eq(3), 'EngagementIndex'].mean()
        gap = round(junior, 2) - round(third, 2)
        assert (round(junior, 2), round(third, 2), round(gap, 2)) == (57.52, 55.81, 1.71)
        values=list(floats(r)) + [gap]
        numbers=set(re.findall(r'\b\d+\.\d{2,4}\b',body))
        for number in random.Random(14).sample(sorted(numbers),12):
            assert any(format(v,'.'+str(len(number.split('.')[1]))+'f')==number for v in values),number
            print(number,end=' ')
        print('verified')

