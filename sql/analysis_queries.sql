
/*
=========================================================
HEALTHCARE INTELLIGENCE - SQL ANALYSIS
Database: Microsoft SQL Server (T-SQL)

Purpose:
Reusable queries for healthcare data analysis.

Expected tables:
dbo.Patients
dbo.Encounters
dbo.Conditions
dbo.Procedures

Note:
These are supplementary SQL examples.
The original project preparation used Python and Power BI.
=========================================================
*/


/* 1. RECORD COUNTS ACROSS ALL DATASETS */

SELECT 'Patients' AS Dataset, COUNT_BIG(*) AS TotalRecords
FROM dbo.Patients

UNION ALL

SELECT 'Encounters', COUNT_BIG(*)
FROM dbo.Encounters

UNION ALL

SELECT 'Conditions', COUNT_BIG(*)
FROM dbo.Conditions

UNION ALL

SELECT 'Procedures', COUNT_BIG(*)
FROM dbo.Procedures;


/* 2. ENCOUNTER VOLUME BY YEAR */

SELECT
    YEAR(e.[START]) AS EncounterYear,
    COUNT_BIG(*) AS TotalEncounters
FROM dbo.Encounters AS e
WHERE e.[START] IS NOT NULL
GROUP BY YEAR(e.[START])
ORDER BY EncounterYear;


/* 3. ENCOUNTERS BY CLASS */

SELECT
    ENCOUNTERCLASS,
    COUNT_BIG(*) AS TotalEncounters
FROM dbo.Encounters
GROUP BY ENCOUNTERCLASS
ORDER BY TotalEncounters DESC;


/* 4. TOP 10 RECORDED CONDITIONS */

SELECT TOP (10)
    DESCRIPTION,
    COUNT_BIG(*) AS ConditionRecords
FROM dbo.Conditions
WHERE NULLIF(LTRIM(RTRIM(DESCRIPTION)), '') IS NOT NULL
GROUP BY DESCRIPTION
ORDER BY ConditionRecords DESC;


/* 5. TOP 10 RECORDED PROCEDURES */

SELECT TOP (10)
    DESCRIPTION,
    COUNT_BIG(*) AS ProcedureRecords
FROM dbo.Procedures
WHERE NULLIF(LTRIM(RTRIM(DESCRIPTION)), '') IS NOT NULL
GROUP BY DESCRIPTION
ORDER BY ProcedureRecords DESC;


/* 6. PROCEDURE RECORDS BY ENCOUNTER CLASS */

SELECT
    e.ENCOUNTERCLASS,
    COUNT_BIG(*) AS ProcedureRecords
FROM dbo.Procedures AS p
INNER JOIN dbo.Encounters AS e
    ON p.ENCOUNTER = e.Id
GROUP BY e.ENCOUNTERCLASS
ORDER BY ProcedureRecords DESC;


/* 7. CONDITION RECORDS BY ENCOUNTER CLASS */

SELECT
    e.ENCOUNTERCLASS,
    COUNT_BIG(*) AS ConditionRecords
FROM dbo.Conditions AS c
INNER JOIN dbo.Encounters AS e
    ON c.ENCOUNTER = e.Id
GROUP BY e.ENCOUNTERCLASS
ORDER BY ConditionRecords DESC;


/* 8. CONDITION STOP-DATE COMPLETENESS */

SELECT
    CASE
        WHEN [STOP] IS NULL THEN 'No STOP date recorded'
        ELSE 'STOP date recorded'
    END AS StopDateStatus,
    COUNT_BIG(*) AS TotalRecords
FROM dbo.Conditions
GROUP BY
    CASE
        WHEN [STOP] IS NULL THEN 'No STOP date recorded'
        ELSE 'STOP date recorded'
    END;


/* 9. PROCEDURE REASON COMPLETENESS */

SELECT
    CASE
        WHEN REASONDESCRIPTION IS NULL
             OR LTRIM(RTRIM(REASONDESCRIPTION)) = ''
        THEN 'No reason recorded'
        ELSE 'Reason recorded'
    END AS ReasonStatus,
    COUNT_BIG(*) AS ProcedureRecords
FROM dbo.Procedures
GROUP BY
    CASE
        WHEN REASONDESCRIPTION IS NULL
             OR LTRIM(RTRIM(REASONDESCRIPTION)) = ''
        THEN 'No reason recorded'
        ELSE 'Reason recorded'
    END;


/* 10. CHECK FOR UNMATCHED CONDITION PATIENT REFERENCES */

SELECT
    COUNT_BIG(*) AS UnmatchedPatientReferences
FROM dbo.Conditions AS c
LEFT JOIN dbo.Patients AS p
    ON c.PATIENT = p.Id
WHERE p.Id IS NULL;


/* 11. AVERAGE PROCEDURE BASE COST BY ENCOUNTER CLASS */

SELECT
    e.ENCOUNTERCLASS,
    COUNT_BIG(*) AS ProcedureRecords,
    AVG(CAST(p.BASE_COST AS DECIMAL(18,2))) AS AverageBaseCost,
    SUM(CAST(p.BASE_COST AS DECIMAL(18,2))) AS TotalBaseCost
FROM dbo.Procedures AS p
INNER JOIN dbo.Encounters AS e
    ON p.ENCOUNTER = e.Id
GROUP BY e.ENCOUNTERCLASS
ORDER BY AverageBaseCost DESC;


/* 12. PROCEDURE RECORDS BY YEAR */

SELECT
    YEAR(p.[DATE]) AS ProcedureYear,
    COUNT_BIG(*) AS ProcedureRecords
FROM dbo.Procedures AS p
WHERE p.[DATE] IS NOT NULL
GROUP BY YEAR(p.[DATE])
ORDER BY ProcedureYear;
