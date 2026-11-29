from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, ALL, dcc, html, ctx

ROOT = Path(__file__).resolve().parent
menu = pd.read_csv(ROOT / 'data/menu_items.csv').fillna({'pieces': 0})
nutrition = pd.read_csv(ROOT / 'data/nutrition_estimates.csv').set_index('item')
item_facts = pd.read_csv(ROOT / 'data/item_facts.csv')
RED, INK, GREEN = '#d92727', '#171717', '#3d7a4a'

def style_fig(fig, title, height=400):
    fig.update_layout(title=title, height=height, paper_bgcolor='white', plot_bgcolor='white',
                      font={'family': 'DM Sans, sans-serif', 'color': INK},
                      margin={'t': 60, 'b': 40, 'l': 10, 'r': 10})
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
        detail = f'{pieces} pc portion'
        if r.category == 'roll': detail = '8 pc roll'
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
    html.Section(className='intro',children=[html.Div('01 / Order Sheet',className='eyebrow'),html.H1('All You Can Eat Sushi'),html.P('How can a diner “beat” AYCE sushi?')]),
    dcc.Store(id='draft-order',data={}),dcc.Store(id='submitted-order',data={}),dcc.Store(id='confirmed-price',data=45),
    dcc.Tabs(id='tabs',value='build',className='tabs',children=[
        dcc.Tab(label='Build Your Plate',value='build',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.Div('THE MENU',className='eyebrow'),html.H2('What can we make for you?'),html.P('Select the dishes you want')]),html.Div(className='price-control',children=[html.Label('BUFFET PRICE TO BEAT · PER PERSON'),dcc.Input(id='buffet-price',type='number',min=0,step=0.5,value=45,className='price-input'),html.Button('Confirm Price',id='confirm-price',n_clicks=0,className='confirm-button'),html.Span(id='price-confirm-message',className='price-confirm-message')]),html.Div(className='paper-menu',children=[html.Div(className='menu-top',children=[html.Strong("GROUP 3'S AYCE SUSHI"),html.Span('AYCE MENU  ·  $45 / PERSON',id='menu-fee')]),html.Div(className='menu-order-layout',children=[html.Div(className='menu-sections',children=[html.Section(className='menu-section',children=[html.H3(cat.upper()),html.Div(className='dish-grid',children=item_rows(cat))]) for cat in CATS]),html.Aside(className='order-cart',children=[html.Div(className='cart-header',children=[html.H3('Your Order'),html.Div(id='order-summary',children='0 portions')]),html.P('Tap + beside a dish to start your order.',id='cart-empty',className='cart-empty'),html.Div(id='cart-items',children=cart_rows()),html.Button('Clear Order',id='clear-order',n_clicks=0,className='clear-button'),html.Button('Send Order to Kitchen  →',id='send-order',n_clicks=0,className='send-button'),html.Div(id='send-message',className='send-message')])])])])),
        dcc.Tab(label='Did You Beat the Buffet?',value='beat',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.Div('THE CHECK',className='eyebrow'),html.H2('Did your order beat the buffet?'),html.P('À la carte value estimates and restaurant ingredient cost are calculated per portion from the supplied data.')]),html.Div(id='beat-content') ])),
        dcc.Tab(label='Track Your Macros',value='macros',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.Div('THE FUEL',className='eyebrow'),html.H2('Where did your plate go?'),html.P('Estimated nutrition for your submitted order. Nutrition values are illustrative estimates from the dataset.')]),html.Div(id='macro-content') ])),
        dcc.Tab(label='Build Your Next Strategy',value='strategy',className='tab',selected_className='tab-on',children=html.Div(className='page',children=[html.Div(className='page-title',children=[html.Div('THE GAME PLAN',className='eyebrow'),html.H2('Choose your buffet persona.'),html.P('Get a suggested order based on what you want to optimize.')]),dcc.Dropdown(id='persona',options=[{'label':x,'value':x} for x in ['Gym Bro','Rice Dodger','DIY Omakase','Rookie']],value='Gym Bro',clearable=False,className='persona-dropdown'),html.Div(id='strategy-content'),html.Div(className='macro-layout',children=[dcc.Graph(id='persona-bar'),dcc.Graph(id='persona-treemap')]),dcc.Graph(id='price-line')]))
    ]),html.Footer('Restaurant COGS and nutrition are estimates based on the supplied sushi dataset. The buffet price is set by you.')
])

@app.callback(Output('confirmed-price','data'),Output('price-confirm-message','children'),Input('confirm-price','n_clicks'),State('buffet-price','value'),prevent_initial_call=True)
def confirm_price(n,price):
    fee=max(0,float(price or 0))
    return fee,f'✓  Price set to {money(fee)} per person'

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

@app.callback(Output('beat-content','children'),Input('submitted-order','data'),Input('confirmed-price','data'))
def beat(order,price):
    fee=max(0,float(price or 0))
    rows=ordered_rows(order); totalval=sum(float(r.price)*q for _,q,r in rows); cogs=sum(float(r.median_cogs)*q for _,q,r in rows)
    table=html.Table([html.Thead(html.Tr([html.Th(x) for x in ['Item','Qty','À la carte value','Restaurant COGS','Item margin']])),html.Tbody([html.Tr([html.Td(name),html.Td(q),html.Td(money(r.price*q)),html.Td(money(r.median_cogs*q)),html.Td(money((r.price-r.median_cogs)*q),className='positive' if r.price>=r.median_cogs else 'negative')]) for name,q,r in rows] or [html.Tr(html.Td('Send an order from Build Your Plate to see your results.',colSpan=5))])])
    diff=totalval-fee; restaurant=fee-cogs
    charts = []
    if rows:
        names = [name for name, q, r in rows]
        values = [float(r.price) * q for name, q, r in rows]
        waterfall = go.Figure(go.Waterfall(
            x=['Buffet fee'] + names + ['Your result'],
            measure=['relative'] * (len(rows) + 1) + ['total'],
            y=[-fee] + values + [0],
            text=[money(-fee)] + [f'+{money(v)}' for v in values] + [money(diff)],
            textposition='outside',
            increasing={'marker': {'color': GREEN}},
            decreasing={'marker': {'color': RED}},
            totals={'marker': {'color': GREEN if diff >= 0 else RED}}))
        waterfall.update_layout(showlegend=False, yaxis_tickprefix='$')
        charts = [dcc.Graph(figure=style_fig(waterfall, 'Eating your way back from the buffet fee', 450))]
    return html.Div([html.Div(className='table-wrap',children=table),html.Div(className='score-grid',children=[html.Div([html.Small('À LA CARTE VALUE'),html.Strong(money(totalval))]),html.Div([html.Small('BUFFET FEE'),html.Strong(money(fee))]),html.Div([html.Small('YOUR BUFFET RESULT'),html.Strong(('You gained ' if diff>=0 else 'You left ')+money(abs(diff)),className='positive' if diff>=0 else 'negative')]),html.Div([html.Small('RESTAURANT PROFIT / (LOSS)'),html.Strong(money(restaurant),className='positive' if restaurant>=0 else 'negative')])]),html.P(f'Buffet result = à la carte value minus {money(fee)}. Restaurant profit estimate = buffet fee minus ingredient COGS.',className='fine-print'), *charts])

@app.callback(Output('macro-content','children'),Input('submitted-order','data'))
def macros(order):
    rows=ordered_rows(order); totals={k:0 for k in ['calories','protein_g','carbs_g','fat_g']}; names=[]; vals=[]
    for name,q,r in rows:
        n=nutrition.loc[name]
        for k in totals: totals[k]+=float(n[k])*q
        names.append(name); vals.append(float(n.calories)*q)
    colors=COLORS[:len(names)] or ['#eee']
    pie=go.Figure(go.Pie(labels=names,values=vals,hole=.56,marker={'colors':colors},textinfo='label+percent',hovertemplate='%{label}<br>%{value:.0f} kcal<extra></extra>'))
    pie.update_layout(title='Estimated calories by dish',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font={'color':'#171717'},margin={'t':55,'b':10,'l':10,'r':10},height=420)
    stats=html.Div(className='macro-stats',children=[html.Div([html.Small(k.replace('_g','').upper()),html.Strong(f"{v:,.0f}{' g' if k!='calories' else ' kcal'}")]) for k,v in totals.items()])
    return html.Div([stats,html.Div(className='macro-layout',children=[dcc.Graph(figure=pie,config={'displayModeBar':False}),html.Div(className='source-list',children=[html.H3('Macro sources by dish'),html.Table([html.Thead(html.Tr([html.Th('Dish'),html.Th('Qty'),html.Th('Protein'),html.Th('Carbs'),html.Th('Fat')])),html.Tbody([html.Tr([html.Td(name),html.Td(q),*[html.Td(f'{float(nutrition.loc[name][k])*q:.0f} g') for k in ['protein_g','carbs_g','fat_g']]]) for name,q,r in rows] or [html.Tr(html.Td('No submitted order yet.',colSpan=5))])])])])])

def picks_bar(picks):
    picks = picks.assign(share=picks.median_cogs / picks.price).sort_values('share')
    fig = px.bar(picks, x='share', y='item', orientation='h', color_discrete_sequence=[RED])
    fig.update_traces(hovertemplate='%{y}<br>%{x:.0%} of the price is ingredients<extra></extra>')
    fig.update_layout(xaxis_tickformat='.0%', xaxis_title=None, yaxis_title=None)
    return style_fig(fig, 'How much of each pick is real food?')

def picks_treemap(picks):
    sold = item_facts.groupby('item', as_index=False).units.sum()
    sold['section'] = sold.item.map(menu.set_index('item').category).map(GROUP)
    sold['group'] = sold.item.isin(picks.item).map({True: 'Your pick', False: 'Rest of menu'})
    fig = px.treemap(sold, path=[px.Constant('Whole menu'), 'section', 'item'], values='units', color='group',
                     color_discrete_map={'Your pick': RED, 'Rest of menu': '#e7e1d6', '(?)': '#f6f3ec'})
    fig.update_traces(hovertemplate='%{label}<br>%{value:,} portions sold (2015-2024)<extra></extra>')
    return style_fig(fig, 'Your picks vs. what everyone orders (size = portions sold)')

@app.callback(Output('price-line','figure'),Input('persona-bar','clickData'),Input('persona-treemap','clickData'))
def price_history(bar_click, tree_click):
    item = 'Sashimi Platter (10pc)'
    if ctx.triggered_id == 'persona-bar' and bar_click:
        item = bar_click['points'][0]['y']
    elif ctx.triggered_id == 'persona-treemap' and tree_click and tree_click['points'][0]['label'] in set(menu.item):
        item = tree_click['points'][0]['label']
    years = item_facts[item_facts.item == item].groupby('year', as_index=False)[['units', 'revenue', 'cogs']].sum()
    years['Menu price'] = years.revenue / years.units
    years['Ingredient cost'] = years.cogs / years.units
    fig = px.line(years, x='year', y=['Menu price', 'Ingredient cost'], markers=True, color_discrete_sequence=[INK, RED])
    fig.update_layout(yaxis_tickprefix='$', xaxis_title=None, yaxis_title=None, legend_title=None,
                      legend={'orientation': 'h', 'y': -0.15})
    return style_fig(fig, f'{item}: price over 10 years (click a bar or tile to change)')

@app.callback(Output('strategy-content','children'),Output('persona-bar','figure'),Output('persona-treemap','figure'),Input('persona','value'))
def strategy(persona):
    candidates=menu.copy()
    if persona=='Gym Bro':
        candidates=candidates.merge(nutrition.reset_index(),on='item').sort_values('protein_g',ascending=False).head(5); detail='Protein-forward picks with a mix of rolls, nigiri and sashimi.'
    elif persona=='Rice Dodger':
        candidates=candidates[~candidates.item.str.contains('Roll|Nigiri|Omakase',case=False)].sort_values('median_cogs',ascending=False).head(5); detail='Rice-free picks ranked by estimated ingredient cost per portion.'
    elif persona=='DIY Omakase':
        candidates=pd.concat([menu[menu.category=='sashimi'].head(1),menu[menu.category=='nigiri'].head(2),menu[menu.category=='roll'].head(1),menu[menu.category=='side'].head(1)]); detail='A chef-style progression: sashimi, nigiri, a roll and a small side.'
    else:
        candidates=menu.merge(nutrition.reset_index(),on='item')
        candidates['fill_per_cost']=candidates['calories']/candidates['median_cogs'].clip(lower=.01)
        candidates=candidates.sort_values(['fill_per_cost','median_cogs'],ascending=[False,True]).head(5)
        detail='Filling calorie estimates per dollar of ingredient cost, with lower-cost picks favored.'
    card = html.Div(className='strategy-card',children=[html.H3(persona),html.P(detail),html.Ul([html.Li(f'{r.item}  ·  ${r.median_cogs:.2f} estimated COGS · ${r.price:.2f} menu value') for r in candidates.itertuples()])])
    return card, picks_bar(candidates), picks_treemap(candidates)

if __name__=='__main__': app.run(debug=False,host='0.0.0.0')
