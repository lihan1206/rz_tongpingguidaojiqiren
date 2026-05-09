import { Button, Card, Input, Modal, Space, Table, Tag, message } from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { api, AlertItem } from '../services/api';

function AlertsPage() {
  const [rows, setRows] = useState<AlertItem[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchAlerts = async () => {
    setLoading(true);
    try {
      const res = await api.get('/alerts');
      setRows(res.data);
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '告警列表加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  const closeAlert = (item: AlertItem) => {
    let handlerName = '';
    Modal.confirm({
      title: '处理告警',
      icon: null,
      content: (
        <div className="danger-note">
          <p>请输入处理人姓名，系统会把本次操作记录到数据库中。</p>
          <Input placeholder="请输入处理人" onChange={(event) => (handlerName = event.target.value)} />
        </div>
      ),
      okText: '确认处理',
      cancelText: '取消',
      onOk: async () => {
        if (!handlerName || handlerName.trim().length < 2) {
          message.warning('请先输入处理人姓名');
          throw new Error('invalid');
        }
        await api.patch(`/alerts/${item.id}/close`, { handler_name: handlerName.trim() });
        message.success('告警状态已更新');
        fetchAlerts();
      }
    });
  };

  return (
    <Card className="soft-card" title="故障告警中心">
      <Table
        rowKey="id"
        loading={loading}
        dataSource={rows}
        scroll={{ x: 980 }}
        columns={[
          { title: '告警类型', dataIndex: 'alert_type' },
          {
            title: '等级',
            dataIndex: 'level_text',
            render: (value: string) => <Tag color={value === '高' ? 'red' : 'orange'}>{value}</Tag>
          },
          { title: '详细说明', dataIndex: 'detail_text' },
          {
            title: '处理状态',
            dataIndex: 'deal_state',
            render: (value: string) => <Tag color={value === '待处理' ? 'volcano' : 'green'}>{value}</Tag>
          },
          { title: '处理人', dataIndex: 'handler_name', render: (value: string | null) => value || '未处理' },
          {
            title: '创建时间',
            dataIndex: 'created_at',
            render: (value: string) => dayjs(value).format('YYYY-MM-DD HH:mm')
          },
          {
            title: '操作',
            render: (_, record: AlertItem) => (
              <Space>
                <Button disabled={record.deal_state === '已处理'} type="primary" ghost onClick={() => closeAlert(record)}>
                  标记已处理
                </Button>
              </Space>
            )
          }
        ]}
      />
    </Card>
  );
}

export default AlertsPage;

