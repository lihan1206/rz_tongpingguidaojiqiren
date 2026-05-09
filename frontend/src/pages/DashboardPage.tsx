import { Card, Col, List, Progress, Row, Skeleton, Space, Statistic, Tag } from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { api, OverviewData } from '../services/api';

function DashboardPage() {
  const [data, setData] = useState<OverviewData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadOverview = async () => {
      setLoading(true);
      try {
        const res = await api.get('/overview');
        setData(res.data);
      } finally {
        setLoading(false);
      }
    };

    loadOverview();
  }, []);

  if (loading) {
    return <Skeleton active paragraph={{ rows: 10 }} />;
  }

  if (!data) {
    return null;
  }

  return (
    <Space direction="vertical" size={20} style={{ width: '100%' }}>
      <Row gutter={[16, 16]}>
        <Col xs={24} md={12} xl={6}>
          <Card className="soft-card">
            <Statistic title="机器人总数" value={data.total_robots} />
          </Card>
        </Col>
        <Col xs={24} md={12} xl={6}>
          <Card className="soft-card">
            <Statistic title="在线设备" value={data.online_robots} valueStyle={{ color: '#15803d' }} />
          </Card>
        </Col>
        <Col xs={24} md={12} xl={6}>
          <Card className="soft-card">
            <Statistic title="待处理告警" value={data.open_alerts} valueStyle={{ color: '#c2410c' }} />
          </Card>
        </Col>
        <Col xs={24} md={12} xl={6}>
          <Card className="soft-card">
            <Statistic title="今日指令数" value={data.today_commands} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} xl={9}>
          <Card className="soft-card" title="电量健康度">
            <Progress
              percent={data.avg_battery}
              strokeColor={{ '0%': '#1768ac', '100%': '#22c55e' }}
              status={data.avg_battery < 30 ? 'exception' : 'active'}
            />
          </Card>
        </Col>
        <Col xs={24} xl={15}>
          <Card className="soft-card" title="最新告警">
            <List
              dataSource={data.latest_alerts}
              renderItem={(item) => (
                <List.Item>
                  <Space direction="vertical" size={2}>
                    <Space>
                      <Tag color={item.level_text === '高' ? 'red' : 'orange'}>{item.alert_type}</Tag>
                      <span>{item.detail_text}</span>
                    </Space>
                    <span className="muted-text">{dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}</span>
                  </Space>
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>

      <Card className="soft-card" title="设备监控态势">
        <Row gutter={[16, 16]}>
          {data.robots.map((robot) => (
            <Col xs={24} md={12} xl={6} key={robot.id}>
              <article className="status-panel">
                <div className="status-head">
                  <h3>{robot.title}</h3>
                  <Tag color={robot.online_flag ? 'green' : 'red'}>{robot.online_flag ? '在线' : '离线'}</Tag>
                </div>
                <p>{robot.robot_code}</p>
                <div className="status-meta">
                  <span>位置：{robot.track_point}</span>
                  <span>温度：{robot.temperature_c.toFixed(1)}°C</span>
                  <span>传感器：{robot.sensor_state}</span>
                  <span>说明：{robot.health_note}</span>
                </div>
                <Progress percent={robot.battery_pct} showInfo={false} />
                <p className="muted-text">最近上报：{dayjs(robot.last_heartbeat_at).format('MM-DD HH:mm')}</p>
              </article>
            </Col>
          ))}
        </Row>
      </Card>
    </Space>
  );
}

export default DashboardPage;

