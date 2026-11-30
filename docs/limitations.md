# Known Limitations and Future Improvements

## Infrastructure

- Google Cloud Shell is an ephemeral environment.
- Automated CD uses temporary staging infrastructure.
- No permanent production server was deployed.
- High availability and disaster recovery are outside scope.

## CI/CD

- Dependency scanning does not gate deployment.
- Images are rebuilt after CI rather than promoting
  the exact tested image artifact.
- Commit-based image tags are not inherently immutable.
- Some GitHub Actions reported Node.js deprecation warnings.

## Security

- Container vulnerability scanning was not implemented.
- Production user authentication was not implemented.
- Dependency auditing does not guarantee complete security.
- Current credential checks do not replace full history scanning.

## Monitoring

- External alert notification delivery was not implemented.
- Only ApplicationDown firing and recovery were tested.
- Other alert rules were validated but not deliberately triggered.
- Process metrics do not represent total container resource usage.
- Long-term monitoring storage was not implemented.

## Testing

- Automated browser end-to-end testing was not implemented.
- Load and stress testing were outside the module scope.
- Rollback testing covered a frontend release.
- Database schema migration rollback was not tested.

## Future Improvements

- Deploy to a permanent staging or production environment.
- Introduce immutable digest-based artifact promotion.
- Gate deployment on security scanning.
- Add container image vulnerability scanning.
- Integrate Alertmanager notifications.
- Implement automated browser testing.
- Add production authentication and authorization.
- Update deprecated GitHub Actions dependencies.
