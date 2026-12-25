"""M2: build margin tables + waterfall chart. Run after: python run.py sql/01_clean.sql sql/02_answers.sql sql/03_experiment.sql sql/04_unit_economics.sql"""
import duckdb, os, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
con = duckdb.connect('zippto.duckdb', read_only=True); q = lambda s: con.execute(s).df()
os.makedirs('report', exist_ok=True)
pd.set_option('display.width', 220); pd.set_option('display.max_columns', 30)

def per_order(group):
    return q(f"""select {group}, sum(orders) orders,
      round(sum(gmv)/sum(orders),2) gmv, round(-sum(discount)/sum(orders),2) discount,
      round(-sum(goods_cost)/sum(orders),2) goods_cost, round(sum(delivery_fee)/sum(orders),2) delivery_fee,
      round(sum(net_rev)/sum(orders),2) net_revenue, round(-sum(rider)/sum(orders),2) rider,
      round(-sum(packaging)/sum(orders),2) packaging, round(-sum(store_cost)/sum(orders),2) store_cost,
      round((sum(net_rev)-sum(rider)-sum(packaging)-sum(store_cost))/sum(orders),2) cm_per_order,
      round((sum(net_rev)-sum(rider)-sum(packaging)-sum(store_cost)+sum(refund_margin_loss))/sum(orders),2) cm_after_refunds,
      round(sum(net_rev)-sum(rider)-sum(packaging)-sum(store_cost)) cm_total
      from m2_hour group by {group} order by {group}""")

band = per_order("band")
hband = per_order("hour_band")
hour = per_order("hr")
city_band = per_order("city, band")
city_hband = per_order("city, hour_band")
for name, df in [('m2_by_band', band), ('m2_by_hour_band', hband), ('m2_by_hour', hour),
                 ('m2_by_city_band', city_band), ('m2_by_city_hour_band', city_hband)]:
    df.to_csv(f'report/{name}.csv', index=False); print(f'\n== {name} =='); print(df.to_string(index=False))

# consistency with Q6 / Q7
assert abs(band.set_index('band').loc['night','cm_per_order'] - (-21.52)) < 0.02
assert abs(band.set_index('band').loc['day','cm_per_order'] - 97.17) < 0.02

# waterfall: GMV -> contribution margin per order, night vs day
fig, axes = plt.subplots(1, 2, figsize=(13, 4.4), sharey=True)
steps = [('GMV','gmv'),('Discount','discount'),('Goods cost\n(78%)','goods_cost'),('Delivery\nfee','delivery_fee'),
         ('Rider','rider'),('Packaging','packaging'),('Night store\ncost','store_cost')]
for ax, b in zip(axes, ['night','day']):
    r = band[band.band==b].iloc[0]; cum = 0; labels=[]
    for i,(lab,col) in enumerate(steps):
        v = r[col]; start = 0 if i==0 else cum
        ax.bar(i, v, bottom=start, color='#2a9d8f' if v>=0 else '#e76f51'); cum = start+v; labels.append(lab)
        ax.text(i, start+v if v>=0 else start, f'{v:+.0f}' if i else f'{v:.0f}', ha='center', va='bottom', fontsize=8)
    ax.bar(len(steps), cum, color='#264653'); labels.append('Contribution\nmargin')
    ax.text(len(steps), max(cum,0), f'{cum:.1f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=8); ax.axhline(0,color='k',lw=.8)
    ax.set_title(f'{b.capitalize()} orders: Rs per order (since launch)'); ax.set_ylim(-70, 640)
plt.tight_layout(); plt.savefig('report/m2_waterfall.png', dpi=150); print('\nSaved report/m2_waterfall.png')

# margin by hour chart
fig, ax = plt.subplots(figsize=(9,3.6))
ax.bar(hour.hr, hour.cm_per_order, color=['#e76f51' if v<0 else '#2a9d8f' for v in hour.cm_per_order])
ax.axhline(0,color='k',lw=.8); ax.set(xlabel='Hour of day (IST)', ylabel='Rs per order', title='Contribution margin per order by hour')
plt.tight_layout(); plt.savefig('report/m2_margin_by_hour.png', dpi=150)

# break-even: night orders per city needed to cover the fixed night store cost (since launch, 8 weeks)
be = q("""select h.city, sum(orders) night_orders, round(sum(net_rev-rider-packaging)/sum(orders),2) contribution_before_store_per_order,
          max(sc.cost) store_cost_pool
          from m2_hour h join store_cost_city sc using(city) where hr<4 group by h.city, sc.cost""")
be['breakeven_orders'] = (be.store_cost_pool / be.contribution_before_store_per_order).round(0)
be['actual_vs_breakeven_pct'] = (100*be.night_orders/be.breakeven_orders).round(1)
tot = pd.DataFrame([{'city':'All','night_orders':be.night_orders.sum(),
  'contribution_before_store_per_order':round((be.night_orders*be.contribution_before_store_per_order).sum()/be.night_orders.sum(),2),
  'store_cost_pool':be.store_cost_pool.sum()}])
tot['breakeven_orders']=(tot.store_cost_pool/tot.contribution_before_store_per_order).round(0)
tot['actual_vs_breakeven_pct']=(100*tot.night_orders/tot.breakeven_orders).round(1)
be = pd.concat([be, tot]); be.to_csv('report/m2_breakeven.csv', index=False)
print('\n== night break-even =='); print(be.to_string(index=False))
