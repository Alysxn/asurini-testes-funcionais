-- Schema equivalente à migration 20200115115809_InitialCreate do SUT.
IF DB_ID('DonationDB') IS NULL
    CREATE DATABASE DonationDB;
GO

USE DonationDB;
GO

IF OBJECT_ID('dbo.DCandidates') IS NULL
    CREATE TABLE dbo.DCandidates (
        id          INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_DCandidates PRIMARY KEY,
        fullName    NVARCHAR(100) NULL,
        mobile      NVARCHAR(16)  NULL,
        email       NVARCHAR(100) NULL,
        age         INT           NOT NULL,
        bloodGroup  NVARCHAR(3)   NULL,
        address     NVARCHAR(100) NULL
    );
GO

IF OBJECT_ID('dbo.__EFMigrationsHistory') IS NULL
    CREATE TABLE dbo.__EFMigrationsHistory (
        MigrationId    NVARCHAR(150) NOT NULL CONSTRAINT PK___EFMigrationsHistory PRIMARY KEY,
        ProductVersion NVARCHAR(32)  NOT NULL
    );
GO

IF NOT EXISTS (SELECT 1 FROM dbo.__EFMigrationsHistory WHERE MigrationId = '20200115115809_InitialCreate')
    INSERT INTO dbo.__EFMigrationsHistory (MigrationId, ProductVersion)
    VALUES ('20200115115809_InitialCreate', '3.0.0');
GO
