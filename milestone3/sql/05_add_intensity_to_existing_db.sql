-- One-time schema update already applied to the existing FitSync Supabase project.
ALTER TABLE fitsync.service ADD COLUMN IF NOT EXISTS intensity VARCHAR(4);
UPDATE fitsync.service SET intensity=CASE service_id
WHEN 'S01' THEN 'High' WHEN 'S02' THEN 'Low' WHEN 'S03' THEN 'High'
WHEN 'S04' THEN 'Low' WHEN 'S05' THEN 'Med' WHEN 'S06' THEN 'Low'
WHEN 'S07' THEN 'Low' WHEN 'S08' THEN 'Low' WHEN 'S09' THEN 'Low'
WHEN 'S10' THEN 'Med' WHEN 'S11' THEN 'Low' WHEN 'S12' THEN 'Low'
ELSE 'Low' END WHERE intensity IS NULL;
ALTER TABLE fitsync.service ALTER COLUMN intensity SET NOT NULL;
ALTER TABLE fitsync.service DROP CONSTRAINT IF EXISTS service_intensity_check;
ALTER TABLE fitsync.service ADD CONSTRAINT service_intensity_check CHECK (intensity IN ('Low','Med','High'));
