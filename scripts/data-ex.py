from odbAccess import openOdb
import csv

# -----------------------------
# USER INPUT
# -----------------------------
odb_path = 'h500.odb'

# Open ODB
odb = openOdb(odb_path)

# Print instances
print("Available instances:")
for inst in odb.rootAssembly.instances.keys():
    print(inst)

instance_name = 'P16GEAR-1'

# Nodes
node_labels = [70,982,978,975,123]

# Fields
temp_field = 'NT11'

phase_fields = {
    'Austenite': 'SDV_FPHASE_AUSTENITE',
    'Bainite': 'SDV_FPHASE_BAINITE',
    'Ferrite': 'SDV_FPHASE_FERRITE',
    'Martensite': 'SDV_FPHASE_MATENSITE'
}

# -----------------------------
# ACCESS MODEL
# -----------------------------
assembly = odb.rootAssembly
instance = assembly.instances[instance_name]
step = odb.steps[list(odb.steps.keys())[0]]

# -----------------------------
# CREATE CSV FILES (one per node)
# -----------------------------
files = {}
writers = {}

header = ['Time', 'Temperature'] + list(phase_fields.keys())

for node in node_labels:
    f = open(f'node_{node}.csv', 'w', newline='')
    writer = csv.writer(f)
    writer.writerow(header)

    files[node] = f
    writers[node] = writer

# -----------------------------
# LOOP OVER FRAMES
# -----------------------------
for frame in step.frames:
    time = frame.frameValue

    temp = frame.fieldOutputs[temp_field]
    phase_data = {k: frame.fieldOutputs[v] for k, v in phase_fields.items()}

    # -----------------------------
    # PHASE: integration point average
    # -----------------------------
    phase_avg = {}
    for key in phase_fields:
        values = phase_data[key].values

        if len(values) > 0:
            avg_val = sum(v.data for v in values) / len(values)
        else:
            avg_val = None

        phase_avg[key] = avg_val

    # -----------------------------
    # LOOP OVER NODES (for temperature)
    # -----------------------------
    for node_label in node_labels:
        node = instance.getNodeFromLabel(node_label)

        temp_subset = temp.getSubset(region=node)

        if len(temp_subset.values) > 0:
            temp_val = temp_subset.values[0].data
        else:
            temp_val = None

        # Write to that node's file
        writers[node_label].writerow(
            [time, temp_val] + [phase_avg[k] for k in phase_fields]
        )

# -----------------------------
# CLOSE FILES
# -----------------------------
for f in files.values():
    f.close()

odb.close()

print("Done. 5 CSV files created (one per node).")