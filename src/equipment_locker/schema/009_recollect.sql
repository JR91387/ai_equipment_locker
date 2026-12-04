-- SPDX-License-Identifier: MIT
-- Locations whose items must be read again on the next scan even if the folder is unchanged: a one-time
-- queue so catalogues from before 008 pick up source URLs. A scan removes each location once it is read.
CREATE TABLE recollect (location_id INTEGER PRIMARY KEY REFERENCES location(id));
INSERT INTO recollect (location_id) SELECT id FROM location;
