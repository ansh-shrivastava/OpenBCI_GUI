from pylsl import resolve_byprop

print("Searching...")

streams = resolve_byprop(
    'name',
    'obci_eeg1'
)

print(streams)

print(streams)
# import pylsl

# print(dir(pylsl))