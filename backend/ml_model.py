import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from models import Product, DailyUsage


# Подготавливаем признаки для Random Forest
def prepare_data(df):
    df = df.copy()

    df["day_of_week"] = df["date"].dt.dayofweek
    df["previous_day"] = df["demand"].shift(1)
    df["previous_week"] = df["demand"].shift(7)

    df["average_7_days"] = (
        df["demand"]
        .shift(1)
        .rolling(window=7)
        .mean()
    )

    df = df.dropna()

    features = [
        "day_of_week",
        "previous_day",
        "previous_week",
        "average_7_days"
    ]

    return df, features


# Получаем историю расхода одного продукта из MySQL
def get_product_history(db, product_id):
    records = (
        db.query(DailyUsage)
        .filter(DailyUsage.product_id == product_id)
        .order_by(DailyUsage.usage_date)
        .all()
    )

    if not records:
        return pd.DataFrame(columns=["date", "demand"])

    # Если за один день есть несколько записей,
    # складываем их в общий дневной расход.
    daily_data = {}

    for record in records:
        usage_date = record.usage_date
        quantity = float(record.quantity_used)

        daily_data[usage_date] = (
            daily_data.get(usage_date, 0) + quantity
        )

    history = pd.DataFrame([
        {
            "date": pd.Timestamp(day),
            "demand": quantity
        }
        for day, quantity in sorted(daily_data.items())
    ])

    return history


# Прогноз одного продукта
def forecast_product(db, product):
    df = get_product_history(db, product.id)

    history_records = len(df)

    # Если данных вообще нет
    if history_records == 0:
        return {
            "product_id": product.id,
            "product": product.name,
            "forecast_period_days": 7,
            "forecast": [],
            "total_forecast": 0,
            "method": "no_data",
            "history_records": 0,
            "data_type": "real"
        }

    history = df["demand"].tolist()
    last_date = df["date"].iloc[-1]

    # При недостатке данных используем средний расход
    # за последние 7 записей.
    if history_records < 60:
        average_demand = float(np.mean(history[-7:]))

        forecast = []

        for i in range(1, 8):
            next_date = last_date + pd.Timedelta(days=i)

            forecast.append({
                "date": str(next_date.date()),
                "predicted_demand": round(average_demand, 2)
            })

        return {
            "product_id": product.id,
            "product": product.name,
            "forecast_period_days": 7,
            "forecast": forecast,
            "total_forecast": round(average_demand * 7, 2),
            "method": "average_fallback",
            "history_records": history_records,
            "data_type": "real"
        }

    # Если истории достаточно, обучаем Random Forest
    prepared, features = prepare_data(df)

    train_data = prepared.iloc[:-7]
    test_data = prepared.iloc[-7:]

    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        max_depth=5
    )

    model.fit(
        train_data[features],
        train_data["demand"]
    )

    # Проверяем качество на последних 7 записях
    test_predictions = model.predict(test_data[features])

    mae = mean_absolute_error(
        test_data["demand"],
        test_predictions
    )

    # Строим прогноз на следующие 7 дней
    forecast = []

    for i in range(1, 8):
        next_date = last_date + pd.Timedelta(days=i)

        input_data = pd.DataFrame([{
            "day_of_week": next_date.dayofweek,
            "previous_day": history[-1],
            "previous_week": history[-7],
            "average_7_days": np.mean(history[-7:])
        }])

        predicted_value = model.predict(input_data[features])[0]

        predicted_value = max(0, round(float(predicted_value), 2))

        forecast.append({
            "date": str(next_date.date()),
            "predicted_demand": predicted_value
        })

        history.append(predicted_value)

    return {
        "product_id": product.id,
        "product": product.name,
        "forecast_period_days": 7,
        "forecast": forecast,
        "total_forecast": round(
            sum(item["predicted_demand"] for item in forecast), 2
        ),
        "method": "random_forest",
        "mae": round(float(mae), 2),
        "history_records": history_records,
        "data_type": "real"
    }


# Прогноз для всех продуктов или одного выбранного продукта
def forecast_next_7_days(db, product_id=None):

    if product_id is not None:
        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if product is None:
            return {
                "error": "Product not found",
                "product_id": product_id
            }

        return forecast_product(db, product)

    products = db.query(Product).all()

    forecasts = []

    for product in products:
        result = forecast_product(db, product)
        forecasts.append(result)

    return {
        "forecast_period_days": 7,
        "products_count": len(forecasts),
        "forecasts": forecasts,
        "data_type": "real"
    }