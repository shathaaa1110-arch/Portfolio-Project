-- users table (DB-03: migration 0002_account_keys_and_phone)
-- Account references use id alone; phone_number is text, not part of the primary key.
CREATE TABLE IF NOT EXISTS users (
    id uuid PRIMARY KEY,
    name TEXT NOT NULL,
    phone_number TEXT UNIQUE NOT NULL,
    push_token TEXT,
    token_version INTEGER NOT NULL DEFAULT 0 CHECK (token_version >= 0),  -- 0013: logout ends earlier tokens
    created_at TIMESTAMP NOT NULL
);

-- groups table
CREATE TABLE IF NOT EXISTS groups (
    id uuid PRIMARY KEY,
    name TEXT NOT NULL,
    organizer_id uuid NOT NULL,
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (organizer_id) REFERENCES users(id)
);

-- group_members table
CREATE TABLE IF NOT EXISTS group_members (
    group_id uuid NOT NULL,
    user_id uuid NOT NULL,
    joined_at TIMESTAMP NOT NULL,
    PRIMARY KEY (group_id, user_id),
    FOREIGN KEY (group_id) REFERENCES groups(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

--outings table
CREATE TABLE IF NOT EXISTS outings (
    id uuid PRIMARY KEY,
    group_id uuid,
    organizer_id uuid NOT NULL,
    name TEXT NOT NULL,
    status TEXT NOT NULL,
    invite_code TEXT NOT NULL,
    starts_at TIMESTAMP NOT NULL,
    district TEXT NOT NULL,
    tiebreak_ends_at TIMESTAMP,
    current_round_id uuid NOT NULL,  -- DB-07 (0012): the one active round; a trigger creates round 1
    code_released_at TIMESTAMPTZ,    -- DB-07 (0012): set when a finished outing frees its invite code
    connector_ref TEXT CONSTRAINT uq_outings_connector_ref UNIQUE, -- 0014: optional Sauce reference
    created_at TIMESTAMP NOT NULL,
    FOREIGN KEY (group_id) REFERENCES groups(id),
    FOREIGN KEY (organizer_id) REFERENCES users(id)
);

-- participants table
CREATE TABLE IF NOT EXISTS participants (
    id uuid PRIMARY KEY,
    outing_id uuid NOT NULL,
    user_id uuid,
    guest_name TEXT,
    attendance TEXT NOT NULL,
    preferences_done BOOLEAN NOT NULL,
    CHECK ((user_id IS NULL) <> (guest_name IS NULL)),
    CONSTRAINT participants_outing_user_unique UNIQUE (outing_id, user_id),
    FOREIGN KEY (outing_id) REFERENCES outings(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Rounds of an outing (DB-07 #14, BE-31 #90: migration 0012_outing_rounds).
CREATE TABLE IF NOT EXISTS outing_rounds (
    id uuid PRIMARY KEY,
    outing_id uuid NOT NULL REFERENCES outings(id) ON DELETE CASCADE,
    number INTEGER NOT NULL CHECK (number >= 1),
    outcome TEXT CHECK (outcome IN ('no_matches')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT outing_rounds_number_unique UNIQUE (outing_id, number),
    CONSTRAINT outing_rounds_outing_id_id_unique UNIQUE (outing_id, id)
);
ALTER TABLE outings ADD CONSTRAINT outings_current_round_fkey FOREIGN KEY (id, current_round_id)
    REFERENCES outing_rounds (outing_id, id) DEFERRABLE INITIALLY DEFERRED;
-- Who was in a round when its suggestions were generated; its result is counted on them.
CREATE TABLE IF NOT EXISTS round_members (
    round_id uuid NOT NULL REFERENCES outing_rounds(id),
    participant_id uuid NOT NULL REFERENCES participants(id),
    PRIMARY KEY (round_id, participant_id)
);
-- An invite code belongs to one outing until that outing releases it (a day after it starts).
CREATE UNIQUE INDEX IF NOT EXISTS ux_outings_invite_code ON outings (invite_code) WHERE code_released_at IS NULL;

-- Account preferences (DB-14: migration 0003_account_preferences).
-- Clean installs do not depend on participants. Existing shared tables retain
-- their participant ownership columns/keys; expansion belongs to #12, Sprint 2.
CREATE TABLE IF NOT EXISTS preferences (
    id uuid PRIMARY KEY,
    user_id uuid NOT NULL,
    liked_cuisines TEXT[],
    allergies TEXT[],
    budget_min INTEGER,
    budget_max INTEGER,
    max_distance_km NUMERIC,
    seating_needs TEXT,
    CONSTRAINT preferences_user_unique UNIQUE (user_id),
    CONSTRAINT preferences_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT preferences_budget_min_nonnegative CHECK (budget_min >= 0),
    CONSTRAINT preferences_budget_max_nonnegative CHECK (budget_max >= 0),
    CONSTRAINT preferences_budget_order CHECK (budget_min <= budget_max),
    CONSTRAINT preferences_distance_positive CHECK (
        max_distance_km > 0 AND max_distance_km::text NOT IN ('NaN', 'Infinity', '-Infinity')
    )
);

-- restaurants table (created if absent by DB-15; search artifacts are migration-managed)
CREATE TABLE IF NOT EXISTS restaurants (
    id INTEGER PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT,
    brand_id INTEGER,
    cuisine TEXT NOT NULL,
    district TEXT NOT NULL,
    latitude NUMERIC,
    longitude NUMERIC,
    spend_low INTEGER,
    spend_high INTEGER,
    price_tier SMALLINT,
    rating NUMERIC,
    rating_count INTEGER,
    quality_score NUMERIC,
    group_fit INTEGER,
    meal_fit_breakfast SMALLINT,
    meal_fit_late_night SMALLINT,
    opening_hours JSONB,
    summary TEXT,
    maps_url TEXT,
    image_url TEXT  -- DB-13: missing actual photo is NULL. Home uses a cuisine illustration
);

-- Saved restaurants (DB-15: migration 0006_saved_restaurants).
-- Remove saved links explicitly before deleting either parent; no cascades.
CREATE TABLE IF NOT EXISTS saved_restaurants (
    user_id UUID NOT NULL,
    restaurant_id INTEGER NOT NULL,
    saved_at TIMESTAMPTZ NOT NULL DEFAULT now(),  -- 0007_saved_at (BE-33)
    CONSTRAINT saved_restaurants_pkey PRIMARY KEY (user_id, restaurant_id),
    CONSTRAINT saved_restaurants_user_id_fkey FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE RESTRICT,
    CONSTRAINT saved_restaurants_restaurant_id_fkey FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(id) ON DELETE RESTRICT
);
CREATE INDEX IF NOT EXISTS ix_saved_restaurants_restaurant_id ON saved_restaurants (restaurant_id);

-- plan_items table (in migrations since 0012: one plan per round)
CREATE TABLE IF NOT EXISTS plan_items (
    id uuid PRIMARY KEY,
    outing_id uuid NOT NULL,
    round_id uuid NOT NULL,
    restaurant_id INTEGER NOT NULL,
    rank INTEGER NOT NULL,
    match_score INTEGER NOT NULL,
    reason TEXT NOT NULL,
    is_winner BOOLEAN NOT NULL,
    CONSTRAINT plan_items_round_restaurant_unique UNIQUE (round_id, restaurant_id),
    CONSTRAINT plan_items_round_rank_unique UNIQUE (round_id, rank),
    CONSTRAINT plan_items_round_fkey FOREIGN KEY (outing_id, round_id) REFERENCES outing_rounds (outing_id, id),
    FOREIGN KEY (outing_id) REFERENCES outings(id),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
);

-- votes table (in migrations since 0012; a vote belongs to its plan item's round)
CREATE TABLE IF NOT EXISTS votes (
    id uuid PRIMARY KEY,
    participant_id uuid NOT NULL,
    plan_item_id uuid NOT NULL,
    liked BOOLEAN NOT NULL,
    is_tiebreak BOOLEAN NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    CONSTRAINT votes_one_per_round_unique UNIQUE (participant_id, plan_item_id, is_tiebreak),
    FOREIGN KEY (participant_id) REFERENCES participants(id),
    FOREIGN KEY (plan_item_id) REFERENCES plan_items(id)
);

-- otp_codes table — DB-08, migration 0009_otp_codes; Authentica delivers only.
-- The API verifies locally and serializes each phone’s code transactions.
CREATE TABLE IF NOT EXISTS otp_codes (
    id UUID PRIMARY KEY,
    phone TEXT NOT NULL,
    code_hash TEXT NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    used_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_otp_codes_phone ON otp_codes (phone);

-- Push notifications (BE-25: migration 0011_notification_events).
CREATE TABLE IF NOT EXISTS notification_events (
    id uuid PRIMARY KEY,
    outing_id uuid NOT NULL REFERENCES outings(id),
    round_key TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('voting_started', 'result')),
    user_id uuid NOT NULL REFERENCES users(id),
    push_token TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'sent', 'failed')),
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    sent_at TIMESTAMPTZ,
    CONSTRAINT notification_events_once UNIQUE (outing_id, round_key, kind, user_id)
);
CREATE INDEX IF NOT EXISTS ix_notification_events_pending ON notification_events (status) WHERE status = 'pending';
