# --- Macro to dynamically call a prototype's setup_frame function ---
# Expected input (via `with storage`): {proto_id:"..."}

$function luamc:prototypes/$(proto_id)/setup_frame