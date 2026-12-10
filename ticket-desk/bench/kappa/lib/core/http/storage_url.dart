import '../config/app_config.dart';

bool _isLoopback(String host) =>
    host == 'localhost' || host == '127.0.0.1' || host == '::1';

Uri reachableStorageUrl(Uri url, AppConfig config) {
  if (_isLoopback(url.host) && !_isLoopback(config.gatewayHost)) {
    return url.replace(host: config.gatewayHost);
  }
  return url;
}
