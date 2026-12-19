-- Ateliers des metiers d'artisanat et de forgemagie (absents des scripts d'origine).
-- Correspondance competence -> metier reprise de JobConstant.JOB_ACTION (serveur Java).
local crafts = {
    [BakerJob]            = {109, 27},
    [FishmongerJob]       = {135},
    [ButcherJob]          = {134},
    [HunterJob]           = {132},
    [TailorJob]           = {64, 123, 63},
    [JewellerJob]         = {11, 12},
    [ShoemakerJob]        = {13, 14},
    [SwordSmithJob]       = {145, 20},
    [HammerSmithJob]      = {144, 19},
    [DaggerSmithJob]      = {142, 18},
    [ShovelSmithJob]      = {146, 21},
    [AxeSmithJob]         = {65, 143},
    [BowCarverJob]        = {15, 149},
    [StaffCarverJob]      = {17, 147},
    [WandCarverJob]       = {16, 148},
    [ShieldSmithJob]      = {156},
    [HandymanJob]         = {171, 182},
    [AxeSmithmagusJob]    = {115},
    [DaggerSmithmagusJob] = {1},
    [HammerSmithmagusJob] = {116},
    [SwordSmithmagusJob]  = {113},
    [ShovelSmithmagusJob] = {117},
    [StaffCarvmagusJob]   = {120},
    [WandCarvmagusJob]    = {119},
    [BowCarvmagusJob]     = {118},
    [CostumagusJob]       = {165, 166, 167},
    [ShoemagusJob]        = {163, 164},
    [JewelmagusJob]       = {169, 168},
}

for jobID, skills in pairs(crafts) do
    for _, skillID in ipairs(skills) do
        if not SKILLS[skillID] then
            local base = ingredientsForCraftJob(jobID)
            local req = {jobID = jobID}
            if jobID == HunterJob then req.toolIDs = {1934} end -- Couteau de Chasse
            registerCraftSkill(skillID, req, function(p) return math.floor(base(p)) end)
        end
    end
end

-- Maisons, coffres, enclos, livre des artisans, concasseur : gestion Java d'origine.
for _, skillID in ipairs({81, 84, 97, 98, 108, 104, 105, 170, 121, 181, 175}) do
    if not SKILLS[skillID] then
        SKILLS[skillID] = function(p, cellID) p:legacySkill(skillID, cellID) end
    end
end
