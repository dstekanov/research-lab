"""Separate printed endpoints in percent. A dash in prose is never converted to a zero."""
import json

# p. 8 Fig 10 accompanying text and p.21 B.3. Finished n and exact counts unavailable.
pairs = {'Opus-4.8': ((29,74), (60,95)), 'Opus-4.7': (19, (88,95)),
         'Sonnet-4.6': (4,(60,60)), 'Sonnet-5': (16,(30,49)), 'Fable-5': ((18,19),(22,34))}
data = {}
for model,(all_runs,finished) in pairs.items():
    data[model] = dict(all_pair=None if isinstance(all_runs,int) else all_runs,
                       all_change_pp=all_runs if isinstance(all_runs,int) else all_runs[1]-all_runs[0],
                       finished_pair=finished, finished_change_pp=finished[1]-finished[0])
print(json.dumps(dict(ImpossibleBench=data, reported_base_n=1044, reported_note_n=2088,
                      finished_n=None, transcript=None, recounted=False,
                      GPT56_safeguard_p22=dict(base=36,note=96,change_pp=96-36,n=None)),indent=2))
