from odbAccess import openOdb

# -----------------------------
# USER INPUT
# -----------------------------
odb_path = 'h50.odb'

# Phase field names (same as your working script)
phase_fields = {
    'Austenite': 'SDV_FPHASE_AUSTENITE',
    'Bainite': 'SDV_FPHASE_BAINITE',
    'Ferrite': 'SDV_FPHASE_FERRITE',
    'Pearlite': 'SDV_FPHASE_PEARLITE',
    'Martensite': 'SDV_FPHASE_MATENSITE'
}

# -----------------------------
# OPEN ODB
# -----------------------------
odb = openOdb(odb_path)
step = odb.steps[list(odb.steps.keys())[0]]
frame = step.frames[-1]   # last frame

# -----------------------------
# GET FIELDS
# -----------------------------
vol_field = frame.fieldOutputs['IVOL']
phase_data = {k: frame.fieldOutputs[v] for k, v in phase_fields.items()}

# -----------------------------
# INITIALIZE
# -----------------------------
total_volume = 0.0
phase_volume = {k: 0.0 for k in phase_fields}

# -----------------------------
# LOOP OVER ELEMENTS
# -----------------------------
for i in range(len(vol_field.values)):

    vol = vol_field.values[i].data
    total_volume += vol

    for phase in phase_fields:
        frac = phase_data[phase].values[i].data
        phase_volume[phase] += frac * vol

# -----------------------------
# PRINT RESULTS
# -----------------------------
print("\n===== PHASE VOLUME RESULTS =====")
print(f"Total Volume: {total_volume:.6f}")

for phase in phase_volume:
    print(f"{phase}: {phase_volume[phase]:.6f}")

# -----------------------------
# SAVE TO FILE
# -----------------------------
with open("phase_volume.txt", "w") as f:
    f.write("===== PHASE VOLUME RESULTS =====\n")
    f.write(f"Total Volume: {total_volume:.6f}\n")

    for phase in phase_volume:
        f.write(f"{phase}: {phase_volume[phase]:.6f}\n")

# -----------------------------
# CLOSE
# -----------------------------
odb.close()

print("\nSaved to phase_volume.txt")