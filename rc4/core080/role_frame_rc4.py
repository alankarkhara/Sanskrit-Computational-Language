"""Common event-role vocabulary for review, not an executable effect."""
def role_frame(predicate, actor, patient, *, recipient=None):
    if type(predicate) is not str or not predicate:
        raise ValueError("a declared predicate is needed")
    return dict(predicate=predicate,kartā=actor,karma=patient,sampradāna=recipient,
                event_occurrence_verified=False,authority_inferred=False)
