-- =============================================
--   FILE: database/tables.sql
--   PURPOSE: Creates all tables for the
--            Vehicle Management System
--   HOW TO RUN: Open in SQL Developer and
--               press F5 to run all at once
-- =============================================


-- ─────────────────────────────────────────────
-- STEP 1: CLEAN UP (Drop tables if they exist)
-- This lets you re-run the script cleanly
-- ─────────────────────────────────────────────

-- Drop in reverse order (child tables first)
-- so foreign keys don't cause errors

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE fuel_records    CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE service_records CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE trips           CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE vehicles        CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE drivers         CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE owners          CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL; END;
/


-- ─────────────────────────────────────────────
-- TABLE 1: OWNERS
-- Stores the people who own the vehicles
-- ─────────────────────────────────────────────

CREATE TABLE owners (
    owner_id    NUMBER          PRIMARY KEY,    -- Unique ID for each owner
    name        VARCHAR2(100)   NOT NULL,       -- Full name (required)
    address     VARCHAR2(200),                  -- Home address
    contact     VARCHAR2(20)    NOT NULL        -- Phone number (required)
);

-- Auto-increment sequence for owner_id
CREATE SEQUENCE owners_seq START WITH 1 INCREMENT BY 1;


-- ─────────────────────────────────────────────
-- TABLE 2: DRIVERS
-- Stores the people who drive the vehicles
-- ─────────────────────────────────────────────

CREATE TABLE drivers (
    driver_id   NUMBER          PRIMARY KEY,    -- Unique ID for each driver
    name        VARCHAR2(100)   NOT NULL,       -- Full name (required)
    license_no  VARCHAR2(50)    NOT NULL,       -- Driving license number
    phone       VARCHAR2(20)    NOT NULL        -- Contact number
);

-- Auto-increment sequence for driver_id
CREATE SEQUENCE drivers_seq START WITH 1 INCREMENT BY 1;


-- ─────────────────────────────────────────────
-- TABLE 3: VEHICLES
-- Main table — stores all vehicle information
-- ─────────────────────────────────────────────

CREATE TABLE vehicles (
    vehicle_id      NUMBER          PRIMARY KEY,    -- Unique ID for each vehicle
    owner_id        NUMBER,                         -- Links to owners table
    model           VARCHAR2(100)   NOT NULL,       -- e.g. Toyota Corolla
    registration_no VARCHAR2(50)    NOT NULL UNIQUE,-- Reg number must be unique
    year            NUMBER(4),                      -- Manufacturing year e.g. 2021
    type            VARCHAR2(50),                   -- Car / Truck / Bus / Bike
    status          VARCHAR2(20)    DEFAULT 'Active', -- Active / Inactive / In Repair

    -- Foreign key: owner_id must exist in owners table
    CONSTRAINT fk_vehicle_owner
        FOREIGN KEY (owner_id) REFERENCES owners(owner_id)
);

-- Auto-increment sequence for vehicle_id
CREATE SEQUENCE vehicles_seq START WITH 1 INCREMENT BY 1;


-- ─────────────────────────────────────────────
-- TABLE 4: TRIPS
-- Records every trip a vehicle makes
-- ─────────────────────────────────────────────

CREATE TABLE trips (
    trip_id         NUMBER          PRIMARY KEY,    -- Unique ID for each trip
    vehicle_id      NUMBER          NOT NULL,       -- Which vehicle was used
    driver_id       NUMBER          NOT NULL,       -- Who drove it
    trip_date       DATE            NOT NULL,       -- When the trip happened
    start_location  VARCHAR2(150),                  -- Where trip started
    end_location    VARCHAR2(150),                  -- Where trip ended
    distance        NUMBER(10,2),                   -- Distance in kilometers
    purpose         VARCHAR2(200),                  -- Reason for the trip

    -- Foreign keys
    CONSTRAINT fk_trip_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id),
    CONSTRAINT fk_trip_driver
        FOREIGN KEY (driver_id)  REFERENCES drivers(driver_id)
);

-- Auto-increment sequence for trip_id
CREATE SEQUENCE trips_seq START WITH 1 INCREMENT BY 1;


-- ─────────────────────────────────────────────
-- TABLE 5: FUEL RECORDS
-- Tracks fuel fill-ups for each vehicle
-- ─────────────────────────────────────────────

CREATE TABLE fuel_records (
    fuel_id         NUMBER          PRIMARY KEY,    -- Unique ID for each fuel entry
    vehicle_id      NUMBER          NOT NULL,       -- Which vehicle was refueled
    fuel_date       DATE            NOT NULL,       -- Date of refueling
    fuel_type       VARCHAR2(30),                   -- Petrol / Diesel / CNG
    quantity        NUMBER(10,2)    NOT NULL,       -- Liters filled
    cost            NUMBER(10,2)    NOT NULL,       -- Total cost in PKR

    -- Foreign key
    CONSTRAINT fk_fuel_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
);

-- Auto-increment sequence for fuel_id
CREATE SEQUENCE fuel_seq START WITH 1 INCREMENT BY 1;


-- ─────────────────────────────────────────────
-- TABLE 6: SERVICE RECORDS
-- Tracks maintenance and repairs for vehicles
-- ─────────────────────────────────────────────

CREATE TABLE service_records (
    service_id      NUMBER          PRIMARY KEY,    -- Unique ID for each service
    vehicle_id      NUMBER          NOT NULL,       -- Which vehicle was serviced
    service_date    DATE            NOT NULL,       -- Date of service
    service_type    VARCHAR2(100)   NOT NULL,       -- Oil Change / Tire Change etc.
    cost            NUMBER(10,2),                   -- Service cost in PKR
    details         VARCHAR2(300),                  -- Extra notes about the service

    -- Foreign key
    CONSTRAINT fk_service_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
);

-- Auto-increment sequence for service_id
CREATE SEQUENCE service_seq START WITH 1 INCREMENT BY 1;


-- =============================================
-- DONE! All 6 tables created successfully.
-- =============================================
-- Tables created:
--   1. owners         → Vehicle owners
--   2. drivers        → Vehicle drivers
--   3. vehicles       → Main vehicle records
--   4. trips          → Trip logs
--   5. fuel_records   → Fuel fill-up logs
--   6. service_records→ Maintenance logs
-- =============================================


-- ─────────────────────────────────────────────
-- SAMPLE DATA (for testing your UI)
-- Run this after creating tables
-- ─────────────────────────────────────────────

-- Add 2 sample owners
INSERT INTO owners VALUES (owners_seq.NEXTVAL, 'Ahmed Khan',   'Bahawalpur, Punjab', '0300-1234567');
INSERT INTO owners VALUES (owners_seq.NEXTVAL, 'Sara Malik',   'Lahore, Punjab',     '0311-9876543');

-- Add 2 sample drivers
INSERT INTO drivers VALUES (drivers_seq.NEXTVAL, 'Ali Hassan',  'LHR-2021-001', '0333-1112233');
INSERT INTO drivers VALUES (drivers_seq.NEXTVAL, 'Usman Tariq', 'BWP-2020-045', '0345-5566778');

-- Add 2 sample vehicles
INSERT INTO vehicles VALUES (vehicles_seq.NEXTVAL, 1, 'Toyota Corolla', 'BWP-2021-001', 2021, 'Car',   'Active');
INSERT INTO vehicles VALUES (vehicles_seq.NEXTVAL, 2, 'Honda CD 70',    'LHR-2019-882', 2019, 'Bike',  'Active');

-- Add 1 sample trip
INSERT INTO trips VALUES (trips_seq.NEXTVAL, 1, 1, SYSDATE, 'Bahawalpur', 'Lahore', 450.5, 'Office Meeting');

-- Add 1 sample fuel record
INSERT INTO fuel_records VALUES (fuel_seq.NEXTVAL, 1, SYSDATE, 'Petrol', 30.5, 6100);

-- Add 1 sample service record
INSERT INTO service_records VALUES (service_seq.NEXTVAL, 1, SYSDATE, 'Oil Change', 2500, 'Regular oil change at 10,000 km');

-- Save all sample data
COMMIT;