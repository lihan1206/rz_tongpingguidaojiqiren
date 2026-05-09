import {
  AlertOutlined,
  DashboardOutlined,
  DeploymentUnitOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  SendOutlined,
  ToolOutlined
} from '@ant-design/icons';
import { Avatar, Button, Layout, Menu, Skeleton, Space, Typography } from 'antd';
import { Suspense, lazy, useEffect, useState } from 'react';
import { Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import ErrorBoundary from './components/ErrorBoundary';
import LoginPage from './pages/LoginPage';
import { clearSession, getUser, isLoggedIn } from './store/auth';

const { Header, Content, Sider } = Layout;
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const RobotsPage = lazy(() => import('./pages/RobotsPage'));
const AlertsPage = lazy(() => import('./pages/AlertsPage'));
const CommandsPage = lazy(() => import('./pages/CommandsPage'));
const MaintenancePage = lazy(() => import('./pages/MaintenancePage'));

type AppShellProps = {
  onLogout: () => void;
};

function AppShell({ onLogout }: AppShellProps) {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const user = getUser();

  const menus = [
    { key: '/', icon: <DashboardOutlined />, label: '运行总览' },
    { key: '/robots', icon: <DeploymentUnitOutlined />, label: '设备管理' },
    { key: '/alerts', icon: <AlertOutlined />, label: '告警中心' },
    { key: '/commands', icon: <SendOutlined />, label: '远程指令' },
    { key: '/maintenance', icon: <ToolOutlined />, label: '维护工单' }
  ];

  return (
    <Layout className="app-layout">
      <Sider
        width={250}
        trigger={null}
        collapsible
        collapsed={collapsed}
        breakpoint="lg"
        className="app-sider"
      >
        <div className="brand-box">
          <div className="brand-mark">瞳骋</div>
          {!collapsed ? <span>远程运维中枢</span> : null}
        </div>
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menus}
          className="nav-menu"
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <Layout>
        <Header className="app-header">
          <Space>
            <Button
              type="text"
              icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={() => setCollapsed((old) => !old)}
            />
            <div>
              <Typography.Title level={4} style={{ margin: 0 }}>
                瞳骋轨道机器人远程诊断与维护管理系统
              </Typography.Title>
              <Typography.Text type="secondary">设备可视化监控、故障诊断与维护闭环</Typography.Text>
            </div>
          </Space>
          <Space>
            <Avatar style={{ backgroundColor: '#1768ac' }}>{user?.displayName?.slice(0, 1) ?? '管'}</Avatar>
            <span>{user?.displayName ?? '系统管理员'}</span>
            <Button
              icon={<LogoutOutlined />}
              onClick={() => {
                clearSession();
                onLogout();
                navigate('/login');
              }}
            >
              退出
            </Button>
          </Space>
        </Header>
        <Content className="app-content">
          <Suspense fallback={<Skeleton active paragraph={{ rows: 8 }} className="soft-card" />}>
            <Routes>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/robots" element={<RobotsPage />} />
              <Route path="/alerts" element={<AlertsPage />} />
              <Route path="/commands" element={<CommandsPage />} />
              <Route path="/maintenance" element={<MaintenancePage />} />
            </Routes>
          </Suspense>
        </Content>
      </Layout>
    </Layout>
  );
}

function App() {
  const [authed, setAuthed] = useState(() => isLoggedIn());

  useEffect(() => {
    const syncAuth = () => setAuthed(isLoggedIn());
    window.addEventListener('storage', syncAuth);
    return () => window.removeEventListener('storage', syncAuth);
  }, []);

  return (
    <ErrorBoundary>
      <Routes>
        <Route
          path="/login"
          element={authed ? <Navigate to="/" replace /> : <LoginPage onLoginSuccess={() => setAuthed(true)} />}
        />
        <Route
          path="/*"
          element={
            authed ? (
              <AppShell onLogout={() => setAuthed(false)} />
            ) : (
              <Navigate to="/login" replace />
            )
          }
        />
      </Routes>
    </ErrorBoundary>
  );
}

export default App;
