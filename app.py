from pathlib import Path
import textwrap
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, ALL, dcc, html, ctx

ROOT = Path(__file__).resolve().parent
menu = pd.read_csv(ROOT / 'data/menu_items.csv').fillna({'pieces': 0})
nutrition = pd.read_csv(ROOT / 'data/nutrition_estimates.csv').set_index('item')
item_facts = pd.read_csv(ROOT / 'data/item_facts.csv')
RED, INK, GREEN = '#c9272c', '#171717', '#376b48'
CREAM, ORANGE, MUTED, LINE = '#f6e3cf', '#ef862e', '#77736c', '#ded8cb'
WARM = ['#7a1418', '#c9272c', '#e0653a', '#ef862e', '#f2b33d', '#e8cf8f', '#376b48', '#8fb39a']

def style_fig(fig, title, subtitle='', height=400):
    if subtitle:
        title = f"{title}<br><span style='font-family:DM Sans;font-size:13px;color:{MUTED}'>{subtitle}</span>"
    fig.update_layout(
        title={'text': title, 'x': 0.02, 'xanchor': 'left',
               'font': {'family': 'Playfair Display, Georgia, serif', 'size': 20, 'color': INK}},
        font={'family': 'DM Sans, Arial, sans-serif', 'size': 13, 'color': INK},
        hoverlabel={'font': {'family': 'DM Sans, Arial, sans-serif'}},
        height=height, paper_bgcolor='white', plot_bgcolor='white',
        margin={'t': 85, 'b': 40, 'l': 10, 'r': 20})
    fig.update_xaxes(tickfont={'family': 'DM Mono, monospace', 'size': 11, 'color': MUTED}, gridcolor=LINE, zeroline=False)
    fig.update_yaxes(tickfont={'family': 'DM Mono, monospace', 'size': 11, 'color': MUTED}, gridcolor=LINE, zeroline=False)
    return fig
    return fig
CATS = ['appetizer', 'nigiri', 'sashimi', 'rolls', 'chef sets', 'drinks', 'dessert']
GROUP = {'side':'appetizer','nigiri':'nigiri','sashimi':'sashimi','roll':'rolls','omakase':'chef sets','drink':'drinks','dessert':'dessert'}
COLORS = ['#d92727','#f28c28','#111111','#e8b84b','#8c2020','#6f8a56','#d45d35']
app = Dash(__name__, assets_folder='assets', title="Group 3's AYCE Sushi")
server = app.server

def money(v): return f'${v:,.2f}'
MENU_PHOTOS = {
    'Sashimi Platter (10pc)': 'sashimi.jpg',
    'Omakase Set (15pc)': 'omakase.jpg',
    'Tuna Nigiri (2pc)': 'tuna_nigiri.png',
    'Yellowtail Nigiri (2pc)': 'yellowtail_nigiri.jpg',
    'Truffle Salmon Roll': 'truffle_salmon_roll.jpg',
    'Salmon Nigiri (2pc)': 'salmon_nigiri.png',
    'Rainbow Roll': 'rainbow_roll.jpg',
    'Dragon Roll': 'dragon_roll.jpg',
    'Spicy Tuna Roll': 'spicy_tuna_roll.jpg',
    'Sapporo Beer': 'sapporo_beer.png',
    'California Roll': 'california_roll.png',
    'Gyoza (6pc)': 'gyoza.jpg',
    'Sake (carafe)': 'sake.jpg',
    'Mochi (3pc)': 'mochi.jpg',
    'Japanese Whisky (shot)': 'whisky.png',
    'Matcha Ice Cream': 'matcha_icecream.jpg',
    'Yuzu Lemonade': 'yuzu_lemonade.jpg',
    'Edamame': 'edamame.png',
    'Miso Soup': 'miso.jpg',
    'Green Tea': 'green_tea.jpg',
}
ROLL_INGREDIENTS = {
    'Truffle Salmon Roll': 'Salmon · avocado · cucumber · truffle · rice · nori',
    'Rainbow Roll': 'Crab · avocado · cucumber · assorted fish · rice · nori',
    'Dragon Roll': 'Eel · avocado · cucumber · eel sauce · rice · nori',
    'Spicy Tuna Roll': 'Tuna · spicy mayo · cucumber · rice · nori',
    'California Roll': 'Crab · avocado · cucumber · rice · nori',
}
def image_for(row):
    filename = MENU_PHOTOS.get(row.item)
    return app.get_asset_url(f'menu/{filename}') if filename else None

def item_rows(cat):
    cards=[]
    for r in menu[menu.category.map(GROUP)==cat].itertuples():
        img=image_for(r)
        pieces=int(r.pieces) if r.pieces else 1
        if r.category in ['nigiri', 'sashimi', 'omakase'] or r.item == 'Mochi (3pc)':
            detail = f'{pieces} pc'
        elif r.item == 'Edamame': detail = '1 portion'
        elif r.category == 'drink' or r.item == 'Matcha Ice Cream': detail = '1 portion'
        elif r.category == 'roll': detail = '8 pc'
        else: detail = f'{pieces} pc'
        ingredients = ROLL_INGREDIENTS.get(r.item, {'Gyoza (6pc)':'Pork · cabbage · ginger · dumpling wrapper','Edamame':'Steamed soybeans · sea salt','Miso Soup':'Miso · tofu · wakame · scallion','Sashimi Platter (10pc)':'Chef-selected sliced fish','Tuna Nigiri (2pc)':'Tuna · seasoned sushi rice','Salmon Nigiri (2pc)':'Salmon · seasoned sushi rice','Yellowtail Nigiri (2pc)':'Yellowtail · seasoned sushi rice'}.get(r.item, ''))
        cards.append(html.Article(className='menu-card',children=[html.Div(className='dish-photo-wrap',children=html.Img(src=img,alt=r.item,className='dish-photo')),html.Div(className='card-info',children=[html.Div(className='card-name',children=[html.Strong(r.item),html.Small(detail)]),html.Small(ingredients,className='ingredients')]),html.Button('+',id={'type':'add-item','item':r.item},n_clicks=0,className='add-button',title=f'Add {r.item}',**{'aria-label':f'Add {r.item}'})]))
    return cards

def cart_rows():
    rows=[]
    for r in menu.itertuples():
        rows.append(html.Div(id={'type':'cart-row','item':r.item},className='cart-row',style={'display':'none'},children=[html.Img(src=image_for(r),alt=r.item),html.Div(className='cart-item-copy',children=[html.Strong(r.item),html.Small('In your order')]),html.Button('−',id={'type':'remove-item','item':r.item},n_clicks=0,className='remove-button',title=f'Remove one {r.item}',**{'aria-label':f'Remove one {r.item}'}),html.Span('0',id={'type':'cart-qty','item':r.item},className='cart-qty')]))
    return rows

app.layout = html.Main(className='app', children=[
    html.Header(className='masthead',children=[html.Div("🍣  Group 3's AYCE Sushi",className='brand'),html.Div('ALL YOU CAN EAT · ONE PRICE',className='mast-note'),html.Div([html.Small('PER PERSON'),html.Strong('$45',id='fee-display',className='fee')],className='fee-stamp')]),
    html.Section(className='intro',children=[html.Div('01 / The Menu',id='intro-section-label',className='eyebrow'),html.H1('All You Can Eat Sushi'),html.P('How can a diner “beat” AYCE sushi?')]),
    dcc.Store(id='draft-order',data={}),dcc.Store(id='submitted-order',data={}),dcc.Store(id='confirmed-price',data=45),
    dcc.Tabs(id='tabs',value='build',className='tabs',children=[
        dcc.Tab(label='Build Your Plate',value='build',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.H2('What can we make for you?'),html.P('Select the dishes you want.')]),html.Div(className='price-control',children=[html.Label('BUFFET PRICE TO BEAT · PER PERSON'),dcc.Slider(id='buffet-price',min=0,max=100,step=1,value=45,marks={0:'$0',25:'$25',50:'$50',75:'$75',100:'$100'},tooltip={'placement':'bottom','always_visible':True})]),html.Div(className='paper-menu',children=[html.Div(className='menu-top',children=[html.Strong("GROUP 3'S AYCE SUSHI"),html.Span('AYCE MENU  ·  $45 / PERSON',id='menu-fee')]),html.Div(className='menu-order-layout',children=[html.Div(className='menu-sections',children=[html.Section(className='menu-section',children=[html.H3(cat.upper()),html.Div(className='dish-grid',children=item_rows(cat))]) for cat in CATS]),html.Aside(className='order-cart',children=[html.Div(className='cart-header',children=[html.H3('Your Order'),html.Div(id='order-summary',children='0 portions')]),html.P('Tap + beside a dish to start your order.',id='cart-empty',className='cart-empty'),html.Div(id='cart-items',children=cart_rows()),html.Button('Clear Order',id='clear-order',n_clicks=0,className='clear-button'),html.Button('Send Order to Kitchen  →',id='send-order',n_clicks=0,className='send-button'),html.Div(id='send-message',className='send-message')])])])])),
        dcc.Tab(label='Did You Beat the Buffet?',value='beat',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.H2('Did your order beat the buffet?'),html.P('À la carte value estimates and restaurant ingredient cost are calculated per portion from the supplied dataset.')]),html.Div(id='beat-kpis'),html.Div(className='table-wrap',children=html.Table([html.Thead(html.Tr([html.Th(x) for x in ['Item','Qty','À la carte value','Restaurant COGS','Item margin']])),html.Tbody(id='beat-table') ])),dcc.Graph(id='progress-chart',config={'displayModeBar':False}),html.Div(className='check-charts',children=[dcc.Graph(id='check-treemap',config={'displayModeBar':False}),dcc.Graph(id='dish-chart',config={'displayModeBar':False})]) ])),
        dcc.Tab(label='Track Your Macros',value='macros',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.H2('What Was in Your Plate?'),html.P('Macro breakdown for your submitted order. Nutrition values are estimates from the dataset.')]),html.Div(id='macro-content'),dcc.Graph(id='protein-scatter',config={'displayModeBar':False}) ])),
        dcc.Tab(label='Your Next Strategy',value='strategy',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.H2('Choose your buffet persona.'),html.P('Get a suggested order based on what you want to optimize.')]),dcc.Dropdown(id='persona',options=[{'label':('The Rookie' if x=='Rookie' else x),'value':x} for x in ['Gym Bro','Rice Dodger','DIY Omakase','Rookie']],value='Gym Bro',clearable=False,className='persona-dropdown'),html.Div(id='strategy-content'),html.Div(className='macro-layout',children=[dcc.Graph(id='persona-bar'),dcc.Graph(id='price-line')]),dcc.Graph(id='persona-treemap')]))
    ]),html.Footer('Restaurant COGS and nutrition are estimates based on the supplied sushi dataset. The buffet price is set by you.')
])

@app.callback(Output('intro-section-label','children'),Input('tabs','value'))
def section_label(tab):
    return {'build':'01 / The Menu','beat':'02 / The Check','macros':'03 / The Macros','strategy':'04 / The Strategy'}.get(tab,'01 / The Menu')

@app.callback(Output('confirmed-price','data'),Input('buffet-price','value'))
def confirm_price(price):
    return max(0,float(price or 0))

@app.callback(Output('fee-display','children'),Output('menu-fee','children'),Input('confirmed-price','data'))
def show_price(price):
    fee=max(0,float(price or 0))
    return money(fee),f'AYCE MENU  ·  {money(fee)} / PERSON'

@app.callback(Output('draft-order','data'),Input({'type':'add-item','item':ALL},'n_clicks'),Input({'type':'remove-item','item':ALL},'n_clicks'),Input('clear-order','n_clicks'),State('draft-order','data'),prevent_initial_call=True)
def update_order(add_clicks,remove_clicks,clear_clicks,order):
    order=dict(order or {})
    triggered=ctx.triggered_id
    if triggered == 'clear-order': return {}
    if not isinstance(triggered,dict): return order
    item=triggered['item']
    if triggered['type']=='add-item':
        order[item]=order.get(item,0)+1
    else:
        order[item]=order.get(item,0)-1
        if order[item]<=0: order.pop(item,None)
    return order

@app.callback(Output('order-summary','children'),Output('cart-empty','style'),Output({'type':'cart-row','item':ALL},'style'),Output({'type':'cart-qty','item':ALL},'children'),Input('draft-order','data'))
def render_cart(order):
    order=order or {}
    count=sum(order.values())
    styles=[]
    quantities=[]
    for name in menu.item:
        qty=order.get(name,0)
        styles.append({'display':'grid'} if qty else {'display':'none'})
        quantities.append(str(qty))
    return f'{count} portions',{'display':'block'} if count==0 else {'display':'none'},styles,quantities

@app.callback(Output('submitted-order','data'),Output('send-message','children'),Input('send-order','n_clicks'),State('draft-order','data'),prevent_initial_call=True)
def submit(n,order):
    count=sum((order or {}).values())
    if not count: return {},'Add a dish to your order before sending it to the kitchen.'
    return dict(order),f'✓  Kitchen ticket sent · {count} portions'

def ordered_rows(order):
    rows=[]
    for name,q in (order or {}).items():
        r=menu[menu.item==name].iloc[0]
        rows.append((name,q,r))
    return rows

@app.callback(Output('beat-kpis','children'),Output('beat-table','children'),Output('progress-chart','figure'),Output('check-treemap','figure'),Output('dish-chart','figure'),Input('submitted-order','data'),Input('confirmed-price','data'),Input('check-treemap','clickData'))
def beat(order,price,tree_click):
    fee=max(0,float(price or 0))
    rows=ordered_rows(order); totalval=sum(float(r.price)*q for _,q,r in rows); cogs=sum(float(r.median_cogs)*q for _,q,r in rows)
    table=html.Table([html.Thead(html.Tr([html.Th(x) for x in ['Item','Qty','À la carte value','Restaurant COGS','Item margin']])),html.Tbody([html.Tr([html.Td(name),html.Td(q),html.Td(money(r.price*q)),html.Td(money(r.median_cogs*q)),html.Td(money((r.price-r.median_cogs)*q),className='positive' if r.price>=r.median_cogs else 'negative')]) for name,q,r in rows] or [html.Tr(html.Td('Send an order from Build Your Plate to see your results.',colSpan=5))])])
    diff=totalval-fee; restaurant=fee-cogs
    progress = go.Figure()
    if rows:
        for i, (name, q, r) in enumerate(rows):
            value = float(r.price) * q
            progress.add_bar(y=[''], x=[value], orientation='h', name=name, customdata=[[name,q,money(value)]], marker_color=WARM[i % len(WARM)],
                        text=f'{name}<br>{money(value)}', textposition='inside', insidetextanchor='middle', textangle=0,
                        hovertemplate='Menu item: %{customdata[0]}<br>Quantity: %{customdata[1]}<br>À la carte value: %{customdata[2]}<extra></extra>')
    if diff < 0:
        remaining=-diff
        progress.add_bar(y=[''],x=[remaining],orientation='h',name='Remaining to buffet price',
            marker_color='#eee6d8',marker_line={'color':MUTED,'width':1},marker_pattern_shape='/',
            text=money(remaining),textposition='inside',insidetextanchor='middle',textfont={'color':INK},
            hovertemplate=f'Remaining to buffet price: {money(remaining)}<extra></extra>')
    progress.add_vline(x=fee, line={'color': INK, 'width': 2, 'dash': 'dash'},
                  annotation_text=f'Buffet price {money(fee)}', annotation_position='top')
    progress.update_layout(barmode='stack', showlegend=False, uniformtext={'minsize': 8, 'mode': 'show'}, xaxis_tickprefix='$', bargap=0.35,
                      xaxis_range=[0, max(fee, totalval, 1) * 1.08])
    style_fig(progress, 'Progress Bar', '', 270)
    categories = menu.copy(); categories['group'] = categories.category.map(GROUP).str.title()
    categories['margin'] = categories.price - categories.median_cogs
    categories['ordered'] = categories.item.isin((order or {}).keys())
    margin_bins=[0,5,10,15,20,25,30,float('inf')]
    margin_labels=['$0–5','$5–10','$10–15','$15–20','$20–25','$25–30','$30+']
    margin_colors=['#c9272c','#df6437','#ed852f','#f2b33d','#d3bc4e','#a0a755','#376b48']
    categories['margin_band']=pd.cut(categories.margin,bins=margin_bins,labels=margin_labels,include_lowest=True)
    tree = px.treemap(categories, path=['group', 'item'], values='median_cogs', color='margin_band',
        color_discrete_map=dict(zip(margin_labels,margin_colors)), custom_data=['item','ordered','median_cogs','margin'])
    tree.update_traces(root={'color':'white'})
    tree.update_traces(marker={'line':{'color':'white','width':2}}, texttemplate='%{label}',
        hovertemplate='%{label}<br>Restaurant COGS: $%{value:.2f}<br>Item Margin: $%{customdata[3]:.2f}<extra></extra>')
    ordered_names=set((order or {}).keys())
    if tree.data:
        trace=tree.data[0]
        linecolors=['black' if str(label) in ordered_names else 'rgba(0,0,0,0)' for label in trace.labels]
        linewidths=[4 if str(label) in ordered_names else 2 for label in trace.labels]
        trace.marker.line.color=linecolors
        trace.marker.line.width=linewidths
    tree.update_layout(uniformtext={'minsize':10,'mode':'hide'})
    tree=style_fig(tree,'Menu by Category','Area = Restaurant COGS<br>Color = Item Margin<br>Ordered Items = Outlined Black',540)
    tree.update_layout(margin={'t':160,'b':40,'l':10,'r':20})
    clicked = None
    if tree_click: clicked=tree_click['points'][0].get('customdata',[None])[0]
    if not clicked or clicked not in set(menu.item): clicked=rows[0][0] if rows else menu.item.iloc[0]
    r=menu[menu.item==clicked].iloc[0]
    servings=fee/float(r.price) if float(r.price)>0 else 0
    dish=go.Figure()
    dish.add_bar(x=['Restaurant COGS','A La Carte Value'],y=[float(r.median_cogs),float(r.price)],marker_color=[ORANGE,GREEN],text=[money(r.median_cogs),money(r.price)],textposition='outside',hovertemplate='%{x}: $%{y:.2f}<extra></extra>')
    dish.update_layout(showlegend=False,yaxis_title=None,yaxis_tickprefix='$',yaxis_rangemode='tozero')
    dish.update_xaxes(showgrid=False); dish.update_yaxes(showgrid=False)
    title='<br>'.join(textwrap.wrap(f'Ordering {servings:.1f} servings of {clicked} ({money(r.price)} each) alone beats your {money(fee)} buffet price.',width=45))
    dish=style_fig(dish,title,'Click a dish in the treemap to compare Restaurant COGS vs A La Carte Value',540)
    dish.update_layout(margin={'t':160,'b':40,'l':10,'r':20})
    return html.Div(className='score-grid',children=[html.Div([html.Small('À LA CARTE VALUE'),html.Strong(money(totalval))]),html.Div([html.Small('BUFFET PRICE'),html.Strong(money(fee))]),html.Div([html.Small('BUFFET RESULT'),html.Strong(('You gained ' if diff>=0 else 'You left ')+money(abs(diff)),className='positive' if diff>=0 else 'negative')]),html.Div([html.Small('RESTAURANT PROFIT / (LOSS)'),html.Strong(money(restaurant),className='positive' if restaurant>=0 else 'negative')])]), table.children[1].children, progress, tree, dish

@app.callback(Output('macro-content','children'),Output('protein-scatter','figure'),Input('submitted-order','data'))
def macros(order):
    rows=ordered_rows(order); totals={k:0 for k in ['calories','protein_g','carbs_g','fat_g']}; names=[]; vals=[]
    for name,q,r in rows:
        n=nutrition.loc[name]
        for k in totals: totals[k]+=float(n[k])*q
        names.append(name); vals.append(float(n.calories)*q)
    colors=(WARM*3)[:len(names)] or ['#eee']
    pie=go.Figure(go.Pie(labels=names,values=vals,hole=.56,marker={'colors':colors},textinfo='label+percent',hovertemplate='%{label}<br>%{value:.0f} kcal<extra></extra>'))
    style_fig(pie, 'Calories by Item', 'Hover a slice for the selected macro value', 420)
    pie.update_layout(showlegend=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    stats=html.Div(className='macro-stats',children=[html.Div([html.Small(k.replace('_g','').upper()),html.Strong(f"{v:,.0f}{' g' if k!='calories' else ' kcal'}")]) for k,v in totals.items()])
    macro_rows=html.Tbody([html.Tr([html.Td(name),html.Td(q),*[html.Td(f'{float(nutrition.loc[name][k])*q:.0f} g') for k in ['protein_g','carbs_g','fat_g']]]) for name,q,r in rows] or [html.Tr(html.Td('No submitted order yet.',colSpan=5))])
    content=html.Div([stats,html.Div(className='macro-layout',children=[html.Div([dcc.RadioItems(id='macro-metric',options=[{'label':'Calories','value':'calories'},{'label':'Protein','value':'protein_g'},{'label':'Carbs','value':'carbs_g'}],value='calories',inline=True,className='macro-toggle'),dcc.Graph(id='macro-donut',figure=pie,config={'displayModeBar':False})]),html.Div(className='source-list',children=[html.H3('Macro Sources by Item'),html.Table([html.Thead(html.Tr([html.Th('Dish'),html.Th('Qty'),html.Th('Protein'),html.Th('Carbs'),html.Th('Fat')])),macro_rows])])])])
    all_items=menu.merge(nutrition.reset_index(),on='item')
    all_items['ordered']=all_items.item.isin((order or {}).keys())
    all_items['order_qty']=all_items.item.map(order or {}).fillna(0)
    scatter=px.scatter(all_items,x='price',y='protein_g',size='calories',color='ordered',color_discrete_map={False:'#c9c7c2',True:RED},custom_data=['item','calories','order_qty'],size_max=28)
    scatter.update_traces(marker={'opacity':0.85,'line':{'color':'white','width':1}},hovertemplate='%{customdata[0]}<br>A La Carte Value: $%{x:.2f}<br>Protein: %{y:.1f} g<br>Calories: %{customdata[1]:.0f}<extra></extra>')
    scatter.update_layout(showlegend=False,xaxis_title='A La Carte Value',yaxis_title='Protein (g)')
    scatter=style_fig(scatter,'Protein vs Buffet Value per Serving','Bubble size = calories · ordered items highlighted in red',480)
    return content,scatter

@app.callback(Output('macro-donut','figure'),Input('macro-metric','value'),Input('submitted-order','data'))
def macro_donut(metric,order):
    rows=ordered_rows(order); names=[]; values=[]
    for name,q,r in rows:
        names.append(name); values.append(float(nutrition.loc[name][metric])*q)
    unit=' kcal' if metric=='calories' else ' g'
    label={'calories':'Calories','protein_g':'Protein','carbs_g':'Carbs'}.get(metric,'Calories')
    colors=(WARM*3)[:len(names)] or ['#eee']
    fig=go.Figure(go.Pie(labels=names,values=values,hole=.56,marker={'colors':colors},textinfo='label+percent',hovertemplate=f'%{{label}}<br>%{{value:.0f}}{unit}<extra></extra>'))
    style_fig(fig,'Calories by Item' if metric=='calories' else f'{label} by Item',f'Hover a slice for {label.lower()}',420)
    fig.update_layout(showlegend=False,paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)')
    return fig

def picks_bar(picks):
    picks = picks.assign(cents=100 * picks.median_cogs / picks.price).sort_values('cents')
    fig = px.bar(picks, x='cents', y='item', orientation='h', color='cents', range_color=[5, 45],
                 color_continuous_scale=[CREAM, ORANGE, RED], text=picks.cents.map(lambda c: f'{c:.0f}¢'))
    fig.update_traces(textposition='outside', cliponaxis=False,
                      hovertemplate='%{y}<br>%{x:.0f}¢ of real food in every $1<extra></extra>')
    fig.update_layout(coloraxis_showscale=False, xaxis_title=None, yaxis_title=None, xaxis_range=[0, 52], xaxis_ticksuffix='¢')
    style_fig(fig, 'Food per Dollar', 'Cents of ingredients in every $1 of menu price. Click a bar →', 420)
    fig.update_yaxes(tickfont={'family': 'DM Sans, Arial, sans-serif', 'size': 13, 'color': INK})
    return fig

def picks_treemap(picks):
    sold = item_facts.groupby('item', as_index=False).units.sum()
    sold['group'] = sold.item.isin(picks.item).map({True: 'Your pick', False: 'Rest of menu'})
    fig = px.treemap(sold, path=[px.Constant('Full menu'), 'item'], values='units', color='group',
                     color_discrete_map={'Your pick': RED, 'Rest of menu': '#eee6d8', '(?)': '#fffdf8'})
    fig.update_traces(texttemplate='%{label}<br>%{percentRoot:.0%}', textfont={'size': 14},
                      marker={'line': {'color': 'white', 'width': 2}},
                      hovertemplate='%{label}<br>%{value:,} portions sold<extra></extra>')
    fig.update_layout(uniformtext={'minsize': 10, 'mode': 'hide'})
    return style_fig(fig, 'What Everyone Else Orders', 'Share of all portions sold, 2015–2024. Red = your picks.', 520)

@app.callback(Output('price-line','figure'),Input('persona-bar','clickData'))
def price_history(bar_click):
    item = bar_click['points'][0]['y'] if bar_click else 'Sashimi Platter (10pc)'
    years = item_facts[item_facts.item == item].groupby('year', as_index=False)[['units', 'revenue', 'cogs']].sum()
    years['price'] = years.revenue / years.units
    years['cost'] = years.cogs / years.units
    fig = go.Figure()
    fig.add_scatter(x=years.year, y=years.cost, name='Ingredient cost', mode='lines+markers',
                    line={'color': ORANGE, 'width': 3}, fill='tozeroy', fillcolor='rgba(239,134,46,0.15)')
    fig.add_scatter(x=years.year, y=years.price, name='Menu price', mode='lines+markers',
                    line={'color': RED, 'width': 3}, fill='tonexty', fillcolor='rgba(201,39,44,0.10)')
    fig.update_traces(hovertemplate='%{x}: $%{y:.2f}')
    fig.update_layout(xaxis_dtick=1, xaxis_tickformat='d', yaxis_tickprefix='$', legend={'orientation': 'h', 'y': -0.15}, hovermode='x unified')
    return style_fig(fig, item, 'What you pay vs. what it costs to make. The gap is the restaurant’s markup.', 420)

@app.callback(Output('strategy-content','children'),Output('persona-bar','figure'),Output('persona-treemap','figure'),Input('persona','value'))
def strategy(persona):
    candidates=menu.copy()
    if persona=='Gym Bro':
        candidates=candidates.merge(nutrition.reset_index(),on='item').sort_values('protein_g',ascending=False).head(5); detail='Protein maxxing.'
    elif persona=='Rice Dodger':
        candidates=candidates[~candidates.item.str.contains('Roll|Nigiri|Omakase',case=False)].sort_values('median_cogs',ascending=False).head(5); detail='Minimal rice while value maxxing.'
    elif persona=='DIY Omakase':
        candidates=pd.concat([menu[menu.category=='sashimi'].head(1),menu[menu.category=='nigiri'].head(2),menu[menu.category=='roll'].head(1),menu[menu.category=='side'].head(1)]); detail='A mix of everything.'
    else:
        candidates=menu.merge(nutrition.reset_index(),on='item')
        candidates['fill_per_cost']=candidates['calories']/candidates['median_cogs'].clip(lower=.01)
        candidates=candidates.sort_values(['fill_per_cost','median_cogs'],ascending=[False,True]).head(5)
        detail='Calorie bombs and low COGS. Restaurants love you.'
    display_persona='The Rookie' if persona=='Rookie' else persona
    card = html.Div(className='strategy-card',children=[html.H3(display_persona),html.P(detail),html.Ul([html.Li(f'{r.item}  ·  ${r.median_cogs:.2f} estimated COGS · ${r.price:.2f} menu value') for r in candidates.itertuples()])])
    return card, picks_bar(candidates), picks_treemap(candidates)

if __name__=='__main__': app.run(debug=False,host='0.0.0.0')
