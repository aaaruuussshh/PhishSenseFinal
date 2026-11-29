"""Export all previously evaluated ablation operating points, validation only."""
import csv
import json
import numpy as np
from . import pipeline_v4 as v


def main():
    r=json.loads((v.REPORT/'v4_validation_metrics.json').read_text())
    rows=v.load_rows('validation.csv')
    y=np.asarray([x['label'] for x in rows]);m=v.membership(rows);n=m.sum(axis=0)
    path=v.REPORT/'v4_ablation_threshold_frontiers.csv'
    fields=['candidate','threshold_lower_open','threshold_upper_closed',*v.SOURCES,
            'pooled_recall','precision','backend_count','backend_fraction','feasible_medium']
    count=0
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for entry in r['candidates']:
            p=np.load(v.REPORT/('v4_validation_predictions_'+entry['name'].lower()+'.npy'))
            fr,(scores,lower,c,rates)=v.frontier(y,p,m)
            assert fr==entry['frontier']
            for i in range(len(scores)):
                feasible=bool(c[i,0]*100>=95*n[0] and c[i,2]*100>=95*n[2] and c[i,1]*10<=n[1] and c[i,3]*10<=n[3])
                writer.writerow({'candidate':entry['name'],'threshold_lower_open':lower[i],
                    'threshold_upper_closed':scores[i],**dict(zip(v.SOURCES,rates[i])),
                    'pooled_recall':c[i,4]/y.sum(),'precision':c[i,4]/c[i,6],
                    'backend_count':c[i,6],'backend_fraction':c[i,6]/len(y),'feasible_medium':feasible})
                count+=1
    r['exhaustive_ablation_frontier_export']={'path':path.name,'operating_point_count':count,
        'threshold_intervals':'(lower,upper]; equal probabilities remain grouped','reference_used':False}
    v.dump('v4_validation_metrics.json',r)
    for name in ['V4_FEATURE_ABLATION.md','URL_ML_V4_REPORT.md']:
        with (v.REPORT/name).open('a',encoding='utf-8') as f:
            f.write('\nAll '+str(count)+' distinct ablation operating points, with the four per-source recall/escalation frontiers, are exported in `v4_ablation_threshold_frontiers.csv`. These use cached validation scores only; no additional model fitting or reference inference.\n')
    print('Exported',count,'validation-only ablation operating points.')


if __name__=='__main__':main()
