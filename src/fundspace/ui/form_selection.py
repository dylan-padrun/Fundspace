"""Pure selection helpers; catalogue order and official IDs are authoritative."""

def selected_form_ids(options, all_forms, selected):
    return list(options) if all_forms else [key for key in options if key in selected]


def toggle_form_id(selected, key):
    return [item for item in selected if item != key] if key in selected else [*selected, key]
