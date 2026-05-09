export default function LoadingButton({
  children,
  loading = false,
  disabled = false,
  onClick,
  type = 'button',
  className = '',
}) {
  return (
    <button
      type={type}
      className={`button ${loading ? 'is-loading' : ''} ${className}`.trim()}
      onClick={onClick}
      disabled={disabled || loading}
    >
      {loading ? '处理中...' : children}
    </button>
  );
}
