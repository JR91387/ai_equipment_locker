-- SPDX-License-Identifier: MIT
-- The source URL an item declares about itself; NULL when it declares none.
ALTER TABLE item ADD COLUMN source_url TEXT;
