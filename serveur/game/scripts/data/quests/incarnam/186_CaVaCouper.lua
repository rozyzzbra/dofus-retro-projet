local q186Step = QuestStep(351, 3728)
q186Step.objectives = {
    TalkWithQuestObjective(759, 870) -- Tenva Lakruche
}
q186Step.rewardFn = QuestBasicReward(75, 0)

Quest(186, {q186Step})
