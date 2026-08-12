from agent import TimelineParser, RootCauseInvestigator, PostmortemWriter


timeline_agent = TimelineParser()
root_cause_agent = RootCauseInvestigator()
writer_agent = PostmortemWriter()


def timeline_task(input_source: str):
    return timeline_agent.run(input_source)


def rootcause_task(timeline_result):
    return root_cause_agent.run(timeline_result)


def report_task(timeline_result, root_cause_result, project_name: str = "Incident Postmortem Drafter"):
    return writer_agent.run(timeline_result, root_cause_result, project_name=project_name)