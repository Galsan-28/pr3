CREATE SCHEMA IF NOT EXISTS sales; CREATE SCHEMA IF NOT EXISTS fin;
CREATE SCHEMA IF NOT EXISTS macro; CREATE SCHEMA IF NOT EXISTS forecast;

CREATE TABLE sales.revenue_monthly (month DATE PRIMARY KEY, revenue_mln NUMERIC(12,2) NOT NULL CHECK (revenue_mln > 0));
CREATE TABLE fin.cost_ebitda_monthly (month DATE PRIMARY KEY, cost_mln NUMERIC(12,2) NOT NULL, ebitda_mln NUMERIC(12,2));
CREATE TABLE macro.factors_monthly (month DATE PRIMARY KEY, usd_rub NUMERIC(8,2), brent_usd NUMERIC(8,2), key_rate NUMERIC(5,2));
CREATE TABLE forecast.revenue_forecast (
  month DATE, model_version TEXT, forecast_mln NUMERIC(12,2), lo80 NUMERIC(12,2), hi80 NUMERIC(12,2),
  created_at TIMESTAMPTZ DEFAULT now(), PRIMARY KEY (month, model_version));
