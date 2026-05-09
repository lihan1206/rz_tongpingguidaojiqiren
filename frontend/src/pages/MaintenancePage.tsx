import {
  Button,
  Card,
  Drawer,
  Form,
  Input,
  Modal,
  Select,
  Space,
  Table,
  message
} from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { api, MaintainItem, RobotItem } from '../services/api';
import { baseSchemas, zodRule } from '../utils/validators';

type MaintainForm = {
  robot_id: number;
  engineer_name: string;
  issue_text: string;
  solution_text: string;
  maintain_way: string;
};

function MaintenancePage() {
  const [rows, setRows] = useState<MaintainItem[]>([]);
  const [robots, setRobots] = useState<RobotItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState<MaintainItem | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [form] = Form.useForm<MaintainForm>();

  const fetchData = async () => {
    setLoading(true);
    try {
      const [maintainRes, robotRes] = await Promise.all([api.get('/maintenances'), api.get('/robots')]);
      setRows(maintainRes.data);
      setRobots(robotRes.data);
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '维护数据加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const openCreate = () => {
    setEditing(null);
    form.resetFields();
    setDrawerOpen(true);
  };

  const openEdit = (item: MaintainItem) => {
    setEditing(item);
    form.setFieldsValue(item);
    setDrawerOpen(true);
  };

  const submitForm = async (values: MaintainForm) => {
    try {
      if (editing) {
        await api.put(`/maintenances/${editing.id}`, values);
        message.success('维护记录已更新');
      } else {
        await api.post('/maintenances', values);
        message.success('维护记录已创建');
      }
      setDrawerOpen(false);
      fetchData();
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '保存失败');
    }
  };

  const removeItem = (item: MaintainItem) => {
    Modal.confirm({
      title: '删除维护记录',
      content: (
        <div className="danger-note">
          <p>你将删除本条维护履历，历史追溯信息会一并消失。</p>
          <p>如果只是补充内容，建议优先使用编辑功能。</p>
        </div>
      ),
      okText: '确认删除',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/maintenances/${item.id}`);
          message.success('维护记录已删除');
          fetchData();
        } catch (error: any) {
          message.error(error.response?.data?.detail ?? '删除失败');
        }
      }
    });
  };

  return (
    <Card
      className="soft-card"
      title="维护记录与工单"
      extra={
        <Button type="primary" onClick={openCreate}>
          新增维护记录
        </Button>
      }
    >
      <Table
        rowKey="id"
        dataSource={rows}
        loading={loading}
        scroll={{ x: 1100 }}
        columns={[
          { title: '机器人 ID', dataIndex: 'robot_id' },
          { title: '工程师', dataIndex: 'engineer_name' },
          { title: '问题描述', dataIndex: 'issue_text' },
          { title: '处理方案', dataIndex: 'solution_text' },
          { title: '维护方式', dataIndex: 'maintain_way' },
          {
            title: '登记时间',
            dataIndex: 'created_at',
            render: (value: string) => dayjs(value).format('YYYY-MM-DD HH:mm')
          },
          {
            title: '操作',
            render: (_, record: MaintainItem) => (
              <Space>
                <Button type="link" onClick={() => openEdit(record)}>
                  编辑
                </Button>
                <Button type="link" danger onClick={() => removeItem(record)}>
                  删除
                </Button>
              </Space>
            )
          }
        ]}
      />

      <Drawer
        title={editing ? '编辑维护记录' : '新增维护记录'}
        open={drawerOpen}
        width={460}
        onClose={() => setDrawerOpen(false)}
      >
        <Form form={form} layout="vertical" onFinish={submitForm}>
          <Form.Item label="目标设备" name="robot_id" rules={[{ required: true, message: '请选择设备' }]}>
            <Select
              placeholder="请选择设备"
              options={robots.map((item) => ({
                label: `${item.title} / ${item.robot_code}`,
                value: item.id
              }))}
            />
          </Form.Item>
          <Form.Item label="工程师" name="engineer_name" rules={[zodRule(baseSchemas.shortText)]}>
            <Input placeholder="请输入工程师姓名" />
          </Form.Item>
          <Form.Item label="问题描述" name="issue_text" rules={[zodRule(baseSchemas.longText)]}>
            <Input.TextArea rows={3} placeholder="请输入问题描述" />
          </Form.Item>
          <Form.Item label="处理方案" name="solution_text" rules={[zodRule(baseSchemas.longText)]}>
            <Input.TextArea rows={3} placeholder="请输入处理方案" />
          </Form.Item>
          <Form.Item label="维护方式" name="maintain_way" rules={[zodRule(baseSchemas.shortText)]}>
            <Select
              options={[
                { label: '远程维护', value: '远程维护' },
                { label: '现场检修', value: '现场检修' },
                { label: '计划保养', value: '计划保养' }
              ]}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" block className="primary-btn">
            保存记录
          </Button>
        </Form>
      </Drawer>
    </Card>
  );
}

export default MaintenancePage;

