# DSA Moderation Lakehouse

```sql daily_volume
select date_key, count(*) as decisions
from agg_daily_platform_category
group by date_key
order by date_key
```

<LineChart data={daily_volume} x=date_key y=decisions />

```sql automation
select platform_key, automation_rate
from agg_automation_rate
order by automation_rate desc
limit 20
```

<BarChart data={automation} x=platform_key y=automation_rate />

```sql categories
select category_key, count(*) as decisions
from agg_daily_platform_category
group by category_key
order by decisions desc
limit 10
```

<BarChart data={categories} x=category_key y=decisions />

```sql time_to_decision
select date_key, avg(days_to_decision) as average_days
from fct_moderation_decision
group by date_key
order by date_key
```

<LineChart data={time_to_decision} x=date_key y=average_days />
