import { Component } from "react";

class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    console.error("FRIDAY ERROR:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          padding: "40px",
          textAlign: "center",
          background: "#0f172a",
          color: "white",
          minHeight: "100vh"
        }}>
          <h1>FRIDAY encountered an error</h1>

          <p>An unexpected error occurred.</p>

          <button onClick={() => window.location.reload()}>
            Reload FRIDAY
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;