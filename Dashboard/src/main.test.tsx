import { afterEach, describe, expect, it, vi } from 'vitest';
import React from 'react';
void React;
import { cleanup, render, screen, waitFor } from '@testing-library/react';
import { App } from './main';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

describe('dashboard shell', () => {
  it('shows all primary sections and the exploration badge', async () => {
    const scenario = {scenario_id:'KAGITHANE_MECIDIYEKOY',retrieved_at:'2026-11-28T17:38:04Z',
      model:{name:'M2-v2',description:'M2-v2 is exploratory.',decision_path_classes:8,recorded_only:['hDeltaB']},
      routes:[{route_id:'R1',distance_km:2,duration_min:4,co2_kg_estimate:.3,co2_method:'COM_2024_per_km_factor_proxy',geometry:[[29,41],[29.01,41.01]],steps:[{idx:0,distance_km:2,duration_min:4,mean_speed_kmh:30,bearing_deg:30,turn_deg:0,goal_bearing_deg:35,way_points:[0,1]}],model_score:.25,selected_by_model:true}],
      selection:{model_route_id:'R1',tie_within_2pct:false,margin_pct_to_second:5},baselines:{B1_shortest:'R1',B2_fastest:'R1',B3_lowest_co2_estimate:'R1',B4_random_seeded:{seed:42,route_id:'R1'},B5_geometric_heading_error:'R1'},agreement:{B1:true,B2:true,B3:true,B4:true,B5:true},excess_vs_best_pct:{distance:0,duration:0,co2_estimate:0},
      spikes:{classes:['E-PG','P-EN','Delta7','FC2','hDeltaB','PFL3','PFL2','DNa02','DNa03'],per_route:{R1:[{step_idx:0,counts:{},times_ms:{'E-PG':[5]},unit_indices:{'E-PG':[1]}}]}}};
    vi.stubGlobal('fetch', vi.fn((url:string)=>Promise.resolve({json:async()=>url==='/api/scenarios'?[{scenario_id:scenario.scenario_id}]:url==='/api/history'?[]:scenario} as Response)));
    render(<App/>);
    for(const label of ['Simulation','SNN Activity','Route Comparison','Results']) expect(screen.getByRole('link',{name:new RegExp(label)})).toBeTruthy();
    expect(screen.getByText('Exploratory — not validated')).toBeTruthy();
    await waitFor(()=>expect(screen.getByRole('heading',{name:'Route overview'})).toBeTruthy());
    expect(screen.getByText('Selected route: R1')).toBeTruthy();
    expect((screen.getByLabelText('Choose saved route scenario') as HTMLSelectElement).value).toBe('KAGITHANE_MECIDIYEKOY');
    expect(screen.getByText(/estimated CO2 \(provisional method:/)).toBeTruthy();
  });
});
