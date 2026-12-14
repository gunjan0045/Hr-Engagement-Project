"""Presentation-only Plotly charts. Employee metric formulas are unchanged."""
from textwrap import wrap
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from src.metrics import SAT_COLS
from src.ui import apply_chart_style, BLUE, RISK_COLORS

RISK_ORDER = ["Low", "Medium", "High"]
PALETTE = [BLUE, "#0D9488", "#7C3AED", "#0284C7", "#DB2777", "#D97706", "#4F46E5", "#059669", "#BE123C"]

def _wrap(value, width=20):
    return "<br>".join(wrap(str(value), width, break_long_words=False))

def _base(fig, height=360):
    apply_chart_style(fig)
    fig.update_layout(height=height)
    return fig

def _empty(message):
    fig = _base(go.Figure())
    fig.add_annotation(text=message,x=.5,y=.5,xref="paper",yref="paper",showarrow=False)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig

def gauge(df, threshold):
    fig=go.Figure(go.Indicator(mode="gauge+number",value=float(df.EngagementIndex.mean()),
        number=dict(suffix=" / 100",font=dict(size=32,color="#0F172A")),
        gauge=dict(axis=dict(range=[0,100],tickvals=[0,20,40,60,80,100]),bar=dict(color=BLUE,thickness=.55),borderwidth=0,
            steps=[dict(range=[0,40],color="#FEE2E2"),dict(range=[40,60],color="#FEF3C7"),dict(range=[60,100],color="#DCFCE7")],
            threshold=dict(line=dict(color="#DC2626",width=3),thickness=.82,value=threshold)),domain=dict(x=[.07,.93],y=[.1,.95])) )
    _base(fig,340)
    fig.update_layout(margin=dict(l=35,r=35,t=35,b=30))
    fig.add_annotation(text=f"Alert threshold: {threshold}/100",x=.5,y=.02,xref="paper",yref="paper",showarrow=False)
    return fig

def engagement_distribution(df, threshold):
    values=df.EngagementIndex.to_numpy(dtype=float)
    counts,edges=np.histogram(values,bins=np.linspace(0,100,13))
    fig=go.Figure(go.Bar(x=((edges[:-1]+edges[1:])/2).tolist(),y=counts.tolist(),width=(np.diff(edges)*.86).tolist(),
        marker=dict(color=edges[:-1].tolist(),colorscale=["#A5B4FC", BLUE, "#0D9488"],cornerradius=7),name="Employees",customdata=[f"{l:.1f} to {r:.1f}" for l,r in zip(edges[:-1],edges[1:])],
        hovertemplate="Engagement: %{customdata}/100<br>Employees: %{y:,}<extra></extra>"))
    if len(values)>1 and np.std(values)>0:
        bandwidth=max(4.,1.06*float(np.std(values))*len(values)**(-.2))
        grid=np.linspace(0,100,220)
        density=np.exp(-.5*((grid[:,None]-values[None,:])/bandwidth)**2).mean(axis=1)/(bandwidth*np.sqrt(2*np.pi))
        fig.add_trace(go.Scatter(x=grid.tolist(),y=(density*len(values)*(edges[1]-edges[0])).tolist(),mode="lines",
            line=dict(color="#6D28D9",width=3),name="Smoothed distribution",
            hovertemplate="Engagement: %{x:.1f}/100<br>Smoothed employees: %{y:.1f}<extra></extra>"))
    _base(fig,340)
    if threshold>0: fig.add_vrect(x0=0,x1=threshold,fillcolor="#FA582D",opacity=.09,line_width=0,layer="below")
    fig.add_vline(x=threshold,line_color="#DC2626",line_dash="dash")
    fig.update_xaxes(title="Employee engagement (0-100)",range=[-1,101])
    fig.update_yaxes(title="Employees (count)",rangemode="tozero")
    return fig

def satisfaction_distribution(df,column):
    counts=df[column].round().value_counts().reindex([1,2,3,4],fill_value=0)
    fig=go.Figure(go.Bar(x=[1,2,3,4],y=counts.tolist(),text=counts.tolist(),textposition="outside",cliponaxis=False,
        marker=dict(color=["#A5B4FC","#6478EB",BLUE,"#0D9488"],cornerradius=8),
        hovertemplate="Rating: %{x}/4<br>Employees: %{y:,}<extra></extra>"))
    _base(fig,300)
    fig.update_xaxes(title="Rating (1-4)",tickvals=[1,2,3,4])
    fig.update_yaxes(title="Employees (count)",range=[0,max(1,counts.max())*1.22])
    fig.update_layout(showlegend=False,bargap=.34)
    return fig

def department_radar(df):
    fig=go.Figure()
    axes=["Job involvement","Job satisfaction","Environment","Relationships"]
    for i,(department,row) in enumerate(df.groupby("Department")[SAT_COLS].mean().iterrows()):
        values=row.tolist()
        fig.add_trace(go.Scatterpolar(r=values+values[:1],theta=axes+axes[:1],name=_wrap(department,25),
            mode="lines+markers",fill="toself" if df.Department.nunique() <= 3 else "none",
            opacity=.8,line=dict(color=PALETTE[i%len(PALETTE)],width=2),
            hovertemplate=department+"<br>%{theta}: %{r:.2f}/4<extra></extra>"))
    _base(fig,430)
    fig.update_layout(margin=dict(l=75,r=75,t=40,b=90),polar=dict(bgcolor="rgba(0,0,0,0)",domain=dict(x=[.1,.9],y=[.1,.94]),
        radialaxis=dict(range=[0,4],tickvals=[1,2,3,4],gridcolor="#E2E8F0",tickfont_size=10),
        angularaxis=dict(gridcolor="#E2E8F0",tickfont_size=11)),legend=dict(orientation="h",x=0,y=-.15,yanchor="top"))
    return fig

def burnout_donut(df):
    counts=df.BurnoutRisk.value_counts().reindex(RISK_ORDER,fill_value=0)
    fig=go.Figure(go.Pie(labels=RISK_ORDER,values=counts.tolist(),hole=.74,sort=False,
        marker=dict(colors=[RISK_COLORS[x] for x in RISK_ORDER],line=dict(color="white",width=5)),
        textinfo="percent",textposition="inside",insidetextfont=dict(color="white",size=12),
        hovertemplate="%{label} burnout risk<br>Employees: %{value:,}<br>Share: %{percent}<extra></extra>"))
    _base(fig,360)
    fig.add_annotation(text=f"<b>{100*counts['High']/len(df):.1f}%</b>",x=.5,y=.56,showarrow=False,font=dict(size=32,color="#DC2626"))
    fig.add_annotation(text="High burnout risk",x=.5,y=.43,showarrow=False,font_size=12)
    fig.update_layout(margin=dict(l=30,r=30,t=20,b=65),legend=dict(orientation="h",x=.5,xanchor="center",y=-.08))
    return fig

def burnout_heatmap(df):
    counts=pd.crosstab(df.WorkLifeBalance.round().astype(int),df.OverTime).reindex(index=[1,2,3,4],columns=["No","Yes"],fill_value=0)
    fig=go.Figure(go.Heatmap(x=["No overtime","Overtime"],y=[1,2,3,4],z=counts.to_numpy().tolist(),
        colorscale=[[0,"#EFF6FF"],[.5,"#93C5FD"],[1,BLUE]],text=counts.to_numpy().tolist(),texttemplate="%{text:,}",textfont_size=15,xgap=5,ygap=5,
        colorbar=dict(title=dict(text="Employees"),thickness=10,len=.75),
        hovertemplate="%{x}<br>Work-life balance: %{y}/4<br>Employees: %{z:,}<extra></extra>"))
    _base(fig,360)
    fig.update_xaxes(title="Overtime status",showgrid=False)
    fig.update_yaxes(title="Work-life balance (1-4)",tickvals=[1,2,3,4],showgrid=False)
    fig.update_layout(margin=dict(l=65,r=70,t=20,b=55))
    return fig

def burnout_treemap(df):
    high=df[df.BurnoutRisk.eq("High")]
    if high.empty: return _empty("No High-burnout employees in this selection.")
    ids,parents,labels,values,colors=["root"],[""],["High burnout risk"],[len(high)],["#FEE2E2"]
    for department,rows in high.groupby("Department"):
        dep=f"department:{department}"
        ids.append(dep);parents.append("root");labels.append(_wrap(department,24));values.append(len(rows));colors.append("#FCA5A5")
        for role,count in rows.groupby("JobRole").size().items():
            ids.append(f"role:{department}:{role}");parents.append(dep);labels.append(_wrap(role,22));values.append(int(count));colors.append("#FECACA")
    fig=go.Figure(go.Treemap(ids=ids,labels=labels,parents=parents,values=values,branchvalues="total",
        marker=dict(colors=colors,line=dict(color="white",width=4)),textinfo="label+value",textfont=dict(size=12,color="#0F172A"),
        pathbar_visible=False,tiling_pad=5,hovertemplate="%{label}<br>High-burnout employees: %{value:,}<extra></extra>"))
    _base(fig,420)
    fig.update_layout(margin=dict(l=0,r=0,t=0,b=0),uniformtext=dict(minsize=11,mode="hide"))
    return fig

def _bars(df,column,axis_title,metric="EngagementIndex",order=None,display_map=None):
    summary=df.groupby(column,observed=True)[metric].agg(["mean","size"])
    if order is not None: summary=summary.reindex([x for x in order if x in summary.index])
    if summary.empty: return _empty("No employees in this comparison.")
    names=[(display_map or {}).get(x,str(x)) for x in summary.index]
    burnout=metric=="BurnoutScore"
    marker=dict(cornerradius=7,color=summary["mean"].tolist() if burnout else PALETTE[:len(names)])
    if burnout: marker.update(colorscale=["#FDBA74","#F97316","#BE123C"],cmin=0,cmax=2)
    if column == "Department" and len(names) > 3:
        fig = go.Figure(go.Bar(y=[_wrap(n, 16) for n in names], x=summary["mean"].tolist(),
            orientation="h", marker=marker, customdata=summary["size"].tolist(),
            texttemplate="%{x:.2f}", textposition="outside", cliponaxis=False,
            hovertemplate="%{y}<br>Average score: %{x:.2f}/2<br>Employees: %{customdata:,}<extra></extra>"))
        _base(fig, max(360, 95 + 38 * len(names)))
        fig.update_xaxes(title="Average burnout score (0-2)", range=[0, 2.2])
        fig.update_yaxes(title=axis_title, autorange="reversed")
        return fig
    unit=2 if burnout else 100
    fig=go.Figure(go.Bar(x=[_wrap(x,18) for x in names],y=summary["mean"].tolist(),marker=marker,
        text=[f"{v:.2f}" if burnout else f"{v:.1f}" for v in summary["mean"]],textposition="outside",cliponaxis=False,
        customdata=[[n,int(c)] for n,c in zip(names,summary["size"])],
        hovertemplate="%{customdata[0]}<br>Average score: %{y:.2f}/"+str(unit)+"<br>Employees: %{customdata[1]:,}<extra></extra>"))
    _base(fig,350)
    fig.update_xaxes(title=axis_title,tickangle=0)
    fig.update_yaxes(title="Average burnout score (0-2)" if burnout else "Average engagement (0-100)",range=[0,2.15 if burnout else 110])
    fig.update_layout(showlegend=False,bargap=.35,margin=dict(l=55,r=20,t=25,b=90))
    return fig

def department_burnout(df):
    return _bars(df,"Department","Department",metric="BurnoutScore")

def overtime_engagement(df):
    return _bars(df,"OverTime","Overtime status",order=["No","Yes"],display_map={"No":"No overtime","Yes":"Overtime"})

def travel_engagement(df):
    return _bars(df,"BusinessTravel","Business travel",order=["Non-Travel","Travel_Rarely","Travel_Frequently"],display_map={"Non-Travel":"No travel","Travel_Rarely":"Rare travel","Travel_Frequently":"Frequent travel"})

def commute_engagement(df):
    return _bars(df,"CommuteBand","Commute distance band")

def role_engagement(df):
    summary=df.groupby("JobRole").EngagementIndex.agg(["mean","size"]).sort_values("mean")
    fig=go.Figure(go.Bar(x=summary["mean"].tolist(),y=[_wrap(x,24) for x in summary.index],orientation="h",
        marker=dict(color=summary["mean"].tolist(),colorscale=["#7C3AED",BLUE,"#0D9488"],cornerradius=6),text=[f"{x:.1f}" for x in summary["mean"]],textposition="outside",cliponaxis=False,
        customdata=[[role,int(c)] for role,c in zip(summary.index,summary["size"])],
        hovertemplate="%{customdata[0]}<br>Engagement: %{x:.2f}/100<br>Employees: %{customdata[1]:,}<extra></extra>"))
    _base(fig,max(340,70+len(summary)*42))
    average=float(df.EngagementIndex.mean())
    fig.add_vline(x=average,line_color="#94A3B8",line_dash="dash")
    fig.add_annotation(x=average,y=1.06,xref="x",yref="paper",text=f"Selection average: {average:.1f}",showarrow=False,font_size=11)
    fig.update_xaxes(title="Average engagement (0-100)",range=[0,110])
    fig.update_yaxes(title="Job role")
    fig.update_layout(margin=dict(l=190,r=40,t=35,b=55),showlegend=False)
    return fig

def _trend(df,column,axis_title):
    summary=df.groupby(column).EngagementIndex.agg(["mean","size"]).sort_index()
    smooth=summary["mean"].rolling(3,center=True,min_periods=1).mean()
    fig=go.Figure(go.Scatter(x=summary.index.tolist(),y=summary["mean"].tolist(),mode="lines+markers",name="Observed average",
        line=dict(color="#5DC8BB",width=1.8),marker=dict(color="#0D9488",size=8,line=dict(color="white",width=1)),customdata=summary["size"].tolist(),
        hovertemplate="Years: %{x}<br>Engagement: %{y:.2f}/100<br>Employees: %{customdata:,}<extra></extra>"))
    fig.add_trace(go.Scatter(x=summary.index.tolist(),y=smooth.tolist(),mode="lines",name="3-group moving average",line=dict(color=BLUE,width=3,shape="spline"),
        hovertemplate="Years: %{x}<br>Smoothed engagement: %{y:.2f}/100<extra></extra>"))
    _base(fig,370)
    fig.update_xaxes(title=axis_title,rangemode="tozero")
    fig.update_yaxes(title="Average engagement (0-100)",range=[0,105])
    return fig

def tenure_engagement(df):
    return _trend(df,"YearsAtCompany","Years at company")

def current_role_engagement(df):
    return _trend(df,"YearsInCurrentRole","Years in current role")

def promotion_scatter(df):
    summary=df.groupby(["YearsSinceLastPromotion","EngagementIndex","BurnoutRisk"],observed=True).size().reset_index(name="Employees")
    fig=go.Figure()
    largest=max(1,int(summary.Employees.max()))
    for risk,offset in zip(RISK_ORDER,[-.12,0,.12]):
        rows=summary[summary.BurnoutRisk.eq(risk)]
        if rows.empty: continue
        fig.add_trace(go.Scatter(x=(rows.YearsSinceLastPromotion+offset).tolist(),y=rows.EngagementIndex.tolist(),mode="markers",name=risk,
            marker=dict(color=RISK_COLORS[risk],size=rows.Employees.tolist(),sizemode="area",sizeref=2*largest/25**2,sizemin=4,opacity=.68,line=dict(color="white",width=.6)),
            customdata=rows[["YearsSinceLastPromotion","Employees"]].to_numpy().tolist(),
            hovertemplate="Years since promotion: %{customdata[0]}<br>Engagement: %{y:.2f}/100<br>Risk: "+risk+"<br>Employees: %{customdata[1]:,}<extra></extra>"))
    _base(fig,390)
    fig.update_xaxes(title="Years since last promotion",range=[-.6,float(df.YearsSinceLastPromotion.max())+.6],dtick=2)
    fig.update_yaxes(title="Employee engagement (0-100)",range=[-3,105])
    return fig

def job_level_engagement(df):
    return _bars(df,"JobLevel","Job level")

def stagnation_engagement(df):
    return _bars(df,"Stagnant","Time since last promotion",order=["Recently promoted","Stagnant (3+ yrs no promo)"],display_map={"Recently promoted":"Under 3 years","Stagnant (3+ yrs no promo)":"3+ years"})

def attrition_engagement(df):
    fig=go.Figure()
    for status,name,color in [(0,"Stayed",BLUE),(1,"Left","#7C3AED")]:
        rows=df[df.Attrition.eq(status)]
        if rows.empty: continue
        fig.add_trace(go.Box(x=[name]*len(rows),y=rows.EngagementIndex.tolist(),name=name,boxpoints="all",jitter=.35,pointpos=0,
            fillcolor="rgba(37,99,235,.12)",line=dict(color=color,width=2),marker=dict(color=color,size=4,opacity=.28),
            hovertemplate=name+"<br>Engagement: %{y:.2f}/100<extra></extra>"))
    _base(fig,390)
    fig.update_xaxes(title="Employee status (context only)")
    fig.update_yaxes(title="Employee engagement (0-100)",range=[-4,105])
    fig.update_layout(showlegend=False)
    return fig

def attrition_burnout(df):
    return _bars(df.assign(Status=df.Attrition.map({0:"Stayed",1:"Left"})),"Status","Employee status (context only)",metric="BurnoutScore",order=["Stayed","Left"])
