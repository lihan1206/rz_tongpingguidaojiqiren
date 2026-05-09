import { Alert, Button, Result } from 'antd';
import { Component, ReactNode } from 'react';

type Props = {
  children: ReactNode;
};

type State = {
  hasError: boolean;
  message: string;
};

class ErrorBoundary extends Component<Props, State> {
  state: State = {
    hasError: false,
    message: ''
  };

  static getDerivedStateFromError(error: Error) {
    return {
      hasError: true,
      message: error.message || '页面出现异常'
    };
  }

  render() {
    if (this.state.hasError) {
      return (
        <Result
          status="500"
          title="页面暂时无法展示"
          subTitle="请刷新页面后重试，系统不会丢失已保存的数据。"
          extra={[
            <Button key="reload" type="primary" onClick={() => window.location.reload()}>
              重新加载
            </Button>
          ]}
        >
          <Alert type="error" message={this.state.message} showIcon />
        </Result>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;

