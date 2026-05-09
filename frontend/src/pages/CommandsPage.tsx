import { Button, Card, Col, Form, Input, Row, Select, Space, Table, message } from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { api, CommandItem, RobotItem } from '../services/api';
import { baseSchemas, zodRule } from '../utils/validators';

type CommandForm = {
  robot_id: number;
  command_name: string;
  command_body: string;
  sender: string;
};

function CommandsPage() {
  const [rows, setRows] = useState<CommandItem[]>([]);
  const [robots, setRobots] = useState<RobotItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [form] = Form.useForm<CommandForm>();

  const fetchData = async () => {
    setLoading(true);
    try {
      const [commandRes, robotRes] = await Promise.all([api.get('/commands'), api.get('/robots')]);
      setRows(commandRes.data);
      setRobots(robotRes.data);
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '数据加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const submitCommand = async (values: CommandForm) => {
    try {
      await api.post('/commands', values);
      message.success('远程指令已下发');
      form.resetFields();
      fetchData();
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '指令下发失败');
    }
  };

  return (
    <Space direction="vertical" size={20} style={{ width: '100%' }}>
      <Card className="soft-card" title="远程维护指令">
        <Form form={form} layout="vertical" onFinish={submitCommand}>
          <Row gutter={16}>
            <Col xs={24} md={12}>
              <Form.Item label="目标设备" name="robot_id" rules={[{ required: true, message: '请选择设备' }]}>
                <Select
                  placeholder="请选择设备"
                  options={robots.map((item) => ({
                    label: `${item.title} / ${item.robot_code}`,
                    value: item.id
                  }))}
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="指令名称" name="command_name" rules={[zodRule(baseSchemas.shortText)]}>
                <Select
                  placeholder="请选择指令"
                  options={[
                    { label: '远程复位', value: '远程复位' },
                    { label: '紧急停机', value: '紧急停机' },
                    { label: '路径切换', value: '路径切换' },
                    { label: '重新建图', value: '重新建图' }
                  ]}
                />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col xs={24} md={12}>
              <Form.Item label="下发人" name="sender" rules={[zodRule(baseSchemas.shortText)]}>
                <Input placeholder="请输入下发人" />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="执行内容" name="command_body" rules={[zodRule(baseSchemas.longText)]}>
                <Input placeholder="请输入执行内容" />
              </Form.Item>
            </Col>
          </Row>
          <Button type="primary" htmlType="submit" className="primary-btn">
            下发指令
          </Button>
        </Form>
      </Card>

      <Card className="soft-card" title="指令记录">
        <Table
          rowKey="id"
          dataSource={rows}
          loading={loading}
          columns={[
            {
              title: '机器人 ID',
              dataIndex: 'robot_id'
            },
            {
              title: '指令名称',
              dataIndex: 'command_name'
            },
            {
              title: '执行内容',
              dataIndex: 'command_body'
            },
            {
              title: '下发状态',
              dataIndex: 'send_status'
            },
            {
              title: '下发人',
              dataIndex: 'sender'
            },
            {
              title: '下发时间',
              dataIndex: 'created_at',
              render: (value: string) => dayjs(value).format('YYYY-MM-DD HH:mm')
            }
          ]}
        />
      </Card>
    </Space>
  );
}

export default CommandsPage;

