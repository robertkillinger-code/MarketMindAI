CREATE SCHEMA IF NOT EXISTS ml;
CREATE TABLE IF NOT EXISTS ml.model_runs (
 run_id text PRIMARY KEY, started_utc text NOT NULL, source_hash text NOT NULL,
 configuration text NOT NULL, last_session date NOT NULL);
CREATE TABLE IF NOT EXISTS ml.model_registry (
 run_id text REFERENCES ml.model_runs, symbol text, horizon integer, model text,
 validation_winner boolean NOT NULL, PRIMARY KEY(run_id,symbol,horizon,model));
CREATE TABLE IF NOT EXISTS ml.model_metrics (
 run_id text, symbol text, horizon integer, model text, phase text,
 n integer, price_mae double precision, return_mae double precision,
 return_rmse double precision, skill double precision,
 PRIMARY KEY(run_id,symbol,horizon,model,phase),
 FOREIGN KEY(run_id,symbol,horizon,model) REFERENCES ml.model_registry);
CREATE TABLE IF NOT EXISTS ml.predictions (
 run_id text, symbol text, horizon integer, model text, phase text,
 origin_date date, trained_through date, origin_close double precision,
 predicted_return double precision, predicted_close double precision,
 PRIMARY KEY(run_id,symbol,horizon,model,phase,origin_date),
 FOREIGN KEY(run_id,symbol,horizon,model) REFERENCES ml.model_registry);
CREATE TABLE IF NOT EXISTS ml.prediction_actuals (
 run_id text REFERENCES ml.model_runs, symbol text, horizon integer, origin_date date,
 target_date date, actual_close double precision, actual_return double precision,
 PRIMARY KEY(run_id,symbol,horizon,origin_date));
CREATE TABLE IF NOT EXISTS ml.feature_importance (
 run_id text, symbol text, horizon integer, model text, feature text, method text,
 importance double precision, PRIMARY KEY(run_id,symbol,horizon,model,feature),
 FOREIGN KEY(run_id,symbol,horizon,model) REFERENCES ml.model_registry);
CREATE OR REPLACE VIEW ml.latest_scorecard AS
SELECT m.run_id,m.symbol,m.horizon,m.model,m.n,m.price_mae,
       round((100*m.return_mae)::numeric,4) AS mae_pct_points,
       round((100*m.skill)::numeric,2) AS improvement_pct,
       CASE WHEN m.model='baseline' OR coalesce(m.skill,0)<=0
            THEN 'ABSTAIN' ELSE 'REVIEW' END AS assessment
FROM ml.model_metrics m JOIN ml.model_registry r USING(run_id,symbol,horizon,model)
WHERE r.validation_winner AND m.phase='test'
AND m.run_id=(SELECT run_id FROM ml.model_runs ORDER BY started_utc DESC LIMIT 1);
