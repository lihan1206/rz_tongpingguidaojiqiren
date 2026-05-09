import {
  Button,
  Card,
  Drawer,
  Form,
  Input,
  InputNumber,
  Modal,
  Select,
  Space,
  Table,
  Tag,
  message
} from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { api, RobotItem } from '../services/api';
import { baseSchemas, zodRule } from '../utils/validators';

type RobotForm = {
  title: string;
  robot_code: string;
  model_name: string;
  route_name: string;
  keeper: string;
};

type HeartbeatForm = {
  battery_pct: number;
  speed_kmh: number;
  track_point: string;
  temperature_c: number;
  sensor_state: string;
  health_note: string;
  online_flag: boolean;
};

function RobotsPage() {
  const [rows, setRows] = useState<RobotItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [pulseOpen, setPulseOpen] = useState(false);
  const [editing, setEditing] = useState<RobotItem | null>(null);
  const [selected, setSelected] = useState<RobotItem | null>(null);
  const [form] = Form.useForm<RobotForm>();
  const [pulseForm] = Form.useForm<HeartbeatForm>();

  const fetchRobots = async () => {
    setLoading(true);
    try {
      const res = await api.get('/robots');
      setRows(res.data);
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '设备列表加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRobots();
  }, []);

  const openCreate = () => {
    setEditing(null);
    form.resetFields();
    setDrawerOpen(true);
  };

  const openEdit = (item: RobotItem) => {
    setEditing(item);
    form.setFieldsValue(item);
    setDrawerOpen(true);
  };

  const openHeartbeat = (item: RobotItem) => {
    setSelected(item);
    pulseForm.setFieldsValue({
      battery_pct: item.battery_pct,
      speed_kmh: item.speed_kmh,
      track_point: item.track_point,
      temperature_c: item.temperature_c,
      sensor_state: item.sensor_state,
      health_note: item.health_note,
      online_flag: item.online_flag
    });
    setPulseOpen(true);
  };

  const submitRobot = async (values: RobotForm) => {
    try {
      if (editing) {
        await api.put(`/robots/${editing.id}`, values);
        message.success('设备信息已更新');
      } else {
        await api.post('/robots', values);
        message.success('设备已创建');
      }
      setDrawerOpen(false);
      fetchRobots();
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '保存失败');
    }
  };

  const submitHeartbeat = async (values: HeartbeatForm) => {
    if (!selected) {
      return;
    }

    try {
      await api.post(`/robots/${selected.id}/heartbeat`, values);
      message.success('状态上报已写入数据库');
      setPulseOpen(false);
      fetchRobots();
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '状态上报失败');
    }
  };

  const askDelete = (item: RobotItem) => {
    Modal.confirm({
      title: `删除 ${item.title}`,
      content: (
        <div className="danger-note">
          <p>删除后将同步移除该设备的状态记录、告警、指令和维护数据。</p>
          <p>此操作不可撤回，请确认是否继续。</p>
        </div>
      ),
      okText: '确认删除',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/robots/${item.id}`);
          message.success('设备已删除');
          fetchRobots();
        } catch (error: any) {
          message.error(error.response?.data?.detail ?? '删除失败');
        }
      }
    });
  };

  return (
    <Card
      className="soft-card"
      title="机器人设备管理"
      extra={
        <Button type="primary" onClick={openCreate}>
          新建设备
        </Button>
      }
    >
      <Table
        rowKey="id"
        loading={loading}
        dataSource={rows}
        scroll={{ x: 1080 }}
        columns={[
          { title: '设备编号', dataIndex: 'robot_code' },
          { title: '设备名称', dataIndex: 'title' },
          { title: '型号', dataIndex: 'model_name' },
          { title: '轨道位置', dataIndex: 'route_name' },
          { title: '负责人', dataIndex: 'keeper' },
          {
            title: '在线状态',
            dataIndex: 'online_flag',
            render: (value: boolean) => <Tag color={value ? 'green' : 'red'}>{value ? '在线' : '离线'}</Tag>
          },
          { title: '电量', dataIndex: 'battery_pct', render: (value: number) => `${value}%` },
          { title: '当前位置', dataIndex: 'track_point' },
          {
            title: '最后心跳',
            dataIndex: 'last_heartbeat_at',
            render: (value: string) => dayjs(value).format('YYYY-MM-DD HH:mm')
          },
          {
            title: '操作',
            render: (_, record: RobotItem) => (
              <Space wrap>
                <Button onClick={() => openHeartbeat(record)}>状态上报</Button>
                <Button type="link" onClick={() => openEdit(record)}>
                  编辑
                </Button>
                <Button type="link" danger onClick={() => askDelete(record)}>
                  删除
                </Button>
              </Space>
            )
          }
        ]}
      />

      <Drawer
        title={editing ? '编辑机器人' : '新建机器人'}
        open={drawerOpen}
        width={420}
        onClose={() => setDrawerOpen(false)}
      >
        <Form form={form} layout="vertical" onFinish={submitRobot}>
          <Form.Item label="设备名称" name="title" rules={[zodRule(baseSchemas.name)]}>
            <Input placeholder="请输入设备名称" />
          </Form.Item>
          <Form.Item label="设备编号" name="robot_code" rules={[zodRule(baseSchemas.code)]}>
            <Input placeholder="请输入设备编号" />
          </Form.Item>
          <Form.Item label="型号" name="model_name" rules={[zodRule(baseSchemas.name)]}>
            <Input placeholder="请输入型号" />
          </Form.Item>
          <Form.Item label="轨道位置" name="route_name" rules={[zodRule(baseSchemas.name)]}>
            <Input placeholder="请输入轨道位置" />
          </Form.Item>
          <Form.Item label="负责人" name="keeper" rules={[zodRule(baseSchemas.shortText)]}>
            <Input placeholder="请输入负责人" />
          </Form.Item>
          <Button type="primary" htmlType="submit" block className="primary-btn">
            保存设备
          </Button>
        </Form>
      </Drawer>

      <Drawer
        title={selected ? `状态上报：${selected.title}` : '状态上报'}
        open={pulseOpen}
        width={420}
        onClose={() => setPulseOpen(false)}
      >
        <Form form={pulseForm} layout="vertical" onFinish={submitHeartbeat}>
          <Form.Item label="电量" name="battery_pct" rules={[{ required: true, message: '请输入电量' }]}>
            <InputNumber min={0} max={100} style={{ width: '100%' }} addonAfter="%" />
          </Form.Item>
          <Form.Item label="速度" name="speed_kmh" rules={[{ required: true, message: '请输入速度' }]}>
            <InputNumber min={0} max={120} style={{ width: '100%' }} addonAfter="km/h" />
          </Form.Item>
          <Form.Item label="当前位置" name="track_point" rules={[zodRule(baseSchemas.track)]}>
            <Input placeholder="请输入当前位置" />
          </Form.Item>
          <Form.Item label="温度" name="temperature_c" rules={[{ required: true, message: '请输入温度' }]}>
            <InputNumber min={-20} max={150} style={{ width: '100%' }} addonAfter="°C" />
          </Form.Item>
          <Form.Item label="传感器状态" name="sensor_state" rules={[zodRule(baseSchemas.shortText)]}>
            <Select
              options={[
                { label: '正常', value: '正常' },
                { label: '偏移告警', value: '偏移告警' },
                { label: '采集延迟', value: '采集延迟' },
                { label: '通信波动', value: '通信波动' }
              ]}
            />
          </Form.Item>
          <Form.Item label="运行说明" name="health_note" rules={[zodRule(baseSchemas.longText)]}>
            <Input.TextArea rows={4} placeholder="请输入运行说明" />
          </Form.Item>
          <Form.Item label="在线状态" name="online_flag" rules={[{ required: true, message: '请选择在线状态' }]}>
            <Select
              options={[
                { label: '在线', value: true },
                { label: '离线', value: false }
              ]}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" block className="primary-btn">
            写入状态
          </Button>
        </Form>
      </Drawer>
    </Card>
  );
}

export default RobotsPage;

