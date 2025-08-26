import polars as pl 

def normalize_schema(df):
    # rename columns, fix types
    required_cols = ["item_type", "slug_type", "item_price", "amount_paid", "amount_over_fmt", "amount_paid_usd"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing: 
        raise ValueError(f"Missing columns: {missing}")
    
    item_type_map = {
    "t": "digital_track",
    "p": "physical",
    "a": "digital_album",
    "b": "bundle"
    }

    slug_type_map = {
        "a": "albums",
        "p": "merch",
        "t": "tracks"
    }

    df = df.with_columns([
            pl.col("item_type").replace(item_type_map).alias("item_type_name"),
            pl.col("slug_type").replace(slug_type_map).alias("slug_type_name"),
        ])
    
    
    df = df.with_columns([
        pl.col("item_price").cast(pl.Float64).alias("initial_price"),
        pl.col("amount_paid").cast(pl.Float64).alias("paid"),
        pl.col("amount_over_fmt").str.replace_all(r"[^0-9.]", "").cast(pl.Float64).alias("over_paid"),
        pl.col("amount_paid_usd").cast(pl.Float64).alias("paid_usd")
    ])
    return df.select(['_id', 'item_type', 'slug_type','country',
        'currency', 'initial_price', 'paid', 'over_paid',
        'paid_usd', 'day_of_sale', 'date_of_sale', 'hour_of_sale'])

def clean_data(df):
    df = df.filter(df["_id"].is_not_null())
    df = df.unique()
    df = df.unique(subset=["_id"])
    # df = df.with_row_index(name="id") IDs in our data are complex strings and may be problematic, we should explore ways to deal with them /!\
    return df

def enrich_data(df):
    df = df.with_columns([
    (pl.col("utc_date") * 1000000).cast(pl.Datetime).dt.strftime("%Y-%m-%d").alias("date_of_sale"),
    (pl.col("utc_date") * 1000000).cast(pl.Datetime).dt.hour().alias("hour_of_sale"),
    (pl.col("utc_date") * 1000000).cast(pl.Datetime).dt.strftime("%A").alias("day_of_sale")
    ])    
    return df

def aggregate_data(df):
    # We will focus on sales by date, including the day of the week, for now.
    # This can be expanded later into more complex aggregations and return more than one single DF
    daily_agg = (
        df.groupby(["date_of_sale", "day_of_sale"])
          .agg([
              pl.col("paid").sum().alias("total_paid"),
              pl.col("paid").mean().alias("avg_paid"),
              pl.col("over_paid").sum().alias("total_overpaid"),
              pl.count().alias("num_sales")
          ])
          .sort("date_of_sale")
    )
    return daily_agg

def transform_all(df):
    df = normalize_schema(df)
    df = clean_data(df)
    df = enrich_data(df)
    df = aggregate_data(df)
    return df
