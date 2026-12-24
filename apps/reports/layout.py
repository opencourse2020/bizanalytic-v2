"""Reading order for revision-four HTML and PDF, independent of stored section order."""


def reading_order(document):
    numbered = list(enumerate(document["sections"], 1))
    result = []

    def panel(key, title, group):
        result.append(dict(key=key, title=title, group=group, panel=key))

    def sections(types, group):
        for number, section in numbered:
            if section["type"] in types:
                result.append(
                    dict(
                        key=section["id"],
                        title=section["title"],
                        group=group,
                        section=section,
                        number=number,
                    )
                )

    panel("report-dashboard", "Executive KPI dashboard", "Summary")
    sections({"summary"}, "Summary")
    if document["kind"] == "advanced":
        panel("report-register", "Opportunity register", "Summary")
    sections({"action_plan"}, "Summary")
    panel("report-comparisons", "Comparative evidence", "Analysis")
    sections({"interpretation"}, "Analysis")
    sections({"scope", "analysis", "opportunities"}, "Evidence")
    sections({"appendix"}, "Evidence")
    if len([item for item in result if "section" in item]) != len(numbered):
        raise ValueError("Unsupported presentation section")
    return result
