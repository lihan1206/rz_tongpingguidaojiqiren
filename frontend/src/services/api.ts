import axios from 'axios';
import { clearSession, getToken } from '../store/auth';

export const api = axios.create({
  baseURL: '/api',
  timeout: 15000
});

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      clearSession();
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export type RobotItem = {
  id: number;
  title: string;
  robot_code: string;
  model_name: string;
  route_name: string;
  keeper: string;
  online_flag: boolean;
  battery_pct: number;
  speed_kmh: number;
  track_point: string;
  temperature_c: number;
  sensor_state: string;
  health_note: string;
  last_heartbeat_at: string;
  created_at: string;
};

export type AlertItem = {
  id: number;
  robot_id: number;
  alert_type: string;
  level_text: string;
  detail_text: string;
  deal_state: string;
  handler_name?: string | null;
  created_at: string;
  finished_at?: string | null;
};

export type CommandItem = {
  id: number;
  robot_id: number;
  command_name: string;
  command_body: string;
  send_status: string;
  sender: string;
  created_at: string;
};

export type MaintainItem = {
  id: number;
  robot_id: number;
  engineer_name: string;
  issue_text: string;
  solution_text: string;
  maintain_way: string;
  created_at: string;
};

export type OverviewData = {
  total_robots: number;
  online_robots: number;
  open_alerts: number;
  today_commands: number;
  avg_battery: number;
  latest_alerts: Array<{
    id: number;
    robot_id: number;
    alert_type: string;
    level_text: string;
    detail_text: string;
    deal_state: string;
    created_at: string;
  }>;
  robots: Array<{
    id: number;
    title: string;
    robot_code: string;
    online_flag: boolean;
    battery_pct: number;
    track_point: string;
    temperature_c: number;
    sensor_state: string;
    health_note: string;
    last_heartbeat_at: string;
  }>;
};

