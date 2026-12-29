# Changelog

## [1.2.0](https://github.com/BigFlubba/OpenHaven/compare/v1.1.3...v1.2.0) (2026-12-29)


### Features

* add Portainer stack deployment guide and compose file ([#77](https://github.com/BigFlubba/OpenHaven/issues/77)) ([e459e1e](https://github.com/BigFlubba/OpenHaven/commit/e459e1e400084e741006f3ab6d2ad1c1a0ffe134)), closes [#76](https://github.com/BigFlubba/OpenHaven/issues/76)
* isolate internal Docker traffic behind edge and internal networks ([#62](https://github.com/BigFlubba/OpenHaven/issues/62)) ([ad932b2](https://github.com/BigFlubba/OpenHaven/commit/ad932b256064a3277a133b8ac8e6f01ef69b749c)), closes [#61](https://github.com/BigFlubba/OpenHaven/issues/61)

## [1.1.3](https://github.com/BigFlubba/OpenHaven/compare/v1.1.2...v1.1.3) (2026-12-28)


### Documentation

* note that release images publish automatically ([#54](https://github.com/BigFlubba/OpenHaven/issues/54)) ([5830b78](https://github.com/BigFlubba/OpenHaven/commit/5830b782f9a7a12083fc61c2f5e507023cd9274a))


### Continuous Integration

* send dispatch inputs as JSON (gh api -f flattens them to 422) ([#52](https://github.com/BigFlubba/OpenHaven/issues/52)) ([a529cab](https://github.com/BigFlubba/OpenHaven/commit/a529cabd8af40e4d058764885c4a610baf2d0acf))

## [1.1.2](https://github.com/BigFlubba/OpenHaven/compare/v1.1.1...v1.1.2) (2026-12-28)


### Documentation

* bump image tag examples to 1.1.1 ([#51](https://github.com/BigFlubba/OpenHaven/issues/51)) ([a6cf9b7](https://github.com/BigFlubba/OpenHaven/commit/a6cf9b736847ea047b30acab76a6625137e2d962))


### Continuous Integration

* grant actions write for the release-please dispatch ([#49](https://github.com/BigFlubba/OpenHaven/issues/49)) ([41fae04](https://github.com/BigFlubba/OpenHaven/commit/41fae047f25620daca3286bc3312301491224648))

## [1.1.1](https://github.com/BigFlubba/OpenHaven/compare/v1.1.0...v1.1.1) (2026-12-28)


### Documentation

* add prebuilt-image install instructions ([#46](https://github.com/BigFlubba/OpenHaven/issues/46)) ([6bc31a1](https://github.com/BigFlubba/OpenHaven/commit/6bc31a1047431fda3e96c80195e43843d1ac9449))


### Continuous Integration

* publish images when release-please cuts a release ([#48](https://github.com/BigFlubba/OpenHaven/issues/48)) ([d260162](https://github.com/BigFlubba/OpenHaven/commit/d2601623cc3eece63aeed104795f4f24ea62537e))
* smoke-test PR image publishing ([#45](https://github.com/BigFlubba/OpenHaven/issues/45)) ([d382a1d](https://github.com/BigFlubba/OpenHaven/commit/d382a1d85e61943afedacc52e05ba53c055305cb))

## [1.1.0](https://github.com/BigFlubba/OpenHaven/compare/v1.0.3...v1.1.0) (2026-12-28)


### Features

* **site:** apply OpenHaven rebrand to the landing site ([#37](https://github.com/BigFlubba/OpenHaven/issues/37)) ([336d4ff](https://github.com/BigFlubba/OpenHaven/commit/336d4fff36f648359460c1bec1e87aba3d3365aa))


### Documentation

* add remote-access guide for Tailscale, NetBird, Cloudflare Tunnel ([#42](https://github.com/BigFlubba/OpenHaven/issues/42)) ([32cdcf7](https://github.com/BigFlubba/OpenHaven/commit/32cdcf7fc36fd2b9167ad6e28aca3496fe52d30d))
* note CI path filtering ([#40](https://github.com/BigFlubba/OpenHaven/issues/40)) ([a4d26f0](https://github.com/BigFlubba/OpenHaven/commit/a4d26f00f14338daa53dff48eae2a66a0ce73ec1))
* split build and reverse-proxy docs, simplify quick start ([#43](https://github.com/BigFlubba/OpenHaven/issues/43)) ([756d1be](https://github.com/BigFlubba/OpenHaven/commit/756d1bed8a63610b3111936ec9ba0998dc6728ce))


### Continuous Integration

* lowercase the GHCR owner in image tags ([#44](https://github.com/BigFlubba/OpenHaven/issues/44)) ([7b99bbb](https://github.com/BigFlubba/OpenHaven/commit/7b99bbb9cf2de517d8285df3b317c84169279155))
* publish backend and updater images to GHCR ([#41](https://github.com/BigFlubba/OpenHaven/issues/41)) ([85a3d46](https://github.com/BigFlubba/OpenHaven/commit/85a3d46009034f9747791d20712142037feab8f9))
* run test jobs only when the code they cover changes ([#39](https://github.com/BigFlubba/OpenHaven/issues/39)) ([b49a847](https://github.com/BigFlubba/OpenHaven/commit/b49a84776e5cde11cdb8eae2548ae038135a15df))

## [1.0.3](https://github.com/BigFlubba/OpenHaven/compare/v1.0.2...v1.0.3) (2026-12-28)


### Build System

* **deps-dev:** bump @types/leaflet from 1.9.22 to 1.9.23 in /web ([b4ad6b0](https://github.com/BigFlubba/OpenHaven/commit/b4ad6b02e59fe6c3e20f5bff421d207f434dc192))
* **deps-dev:** bump @vitejs/plugin-react from 6.1.0 to 6.4.0 in /web ([9eb0361](https://github.com/BigFlubba/OpenHaven/commit/9eb0361b3c2459ad4793d220e1cbace620939f70))
* **deps-dev:** bump typescript from 5.9.3 to 7.1.2 in /web ([7c43a99](https://github.com/BigFlubba/OpenHaven/commit/7c43a992d7fac464a1e8497a4af78a0a1655f2f8))
* **deps-dev:** bump vite from 8.3.5 to 8.4.6 in /web ([e0a5e68](https://github.com/BigFlubba/OpenHaven/commit/e0a5e682ea04c0865a83d51e7b5747619facb1d0))
* **deps:** bump actions/checkout from 4.4.0 to 7.0.1 ([d4c9968](https://github.com/BigFlubba/OpenHaven/commit/d4c99683695d229fa5cf770102f151428c256a04))
* **deps:** bump actions/deploy-pages from 4.0.5 to 5.0.1 ([c483362](https://github.com/BigFlubba/OpenHaven/commit/c483362bc792dac31c42a0356294d313a261e1fa))
* **deps:** bump actions/setup-java from 4.9.1 to 6.3.0 ([161e599](https://github.com/BigFlubba/OpenHaven/commit/161e5998adab26125a2bbca026b854115b20c201))
* **deps:** bump actions/upload-artifact from 4.6.2 to 7.0.2 ([602f803](https://github.com/BigFlubba/OpenHaven/commit/602f803c79dd04a34e66ad90f1da3d3d0c0d1d8f))
* **deps:** bump android_intent_plus from 5.3.1 to 6.1.0 in /app ([7068a71](https://github.com/BigFlubba/OpenHaven/commit/7068a719d1018af4e2d0cfa6c086ec5293524a3d))
* **deps:** bump github.com/coder/websocket from 1.8.15 to 1.8.17 in /backend ([ddafd5c](https://github.com/BigFlubba/OpenHaven/commit/ddafd5c3fe3ba4b8754c725df2f03df44f8334c1))
* **deps:** bump github.com/go-chi/chi/v5 from 5.3.1 to 5.5.0 in /backend ([7bec6d0](https://github.com/BigFlubba/OpenHaven/commit/7bec6d0c0d6b7a9841a9f2c86a4ab426ba2fb423))
* **deps:** bump github.com/golang-jwt/jwt/v5 from 5.3.1 to 5.4.0 in /backend ([f721fb6](https://github.com/BigFlubba/OpenHaven/commit/f721fb60046d5cd9b3ecb9009278dd9fb45891cd))
* **deps:** bump github.com/golang-migrate/migrate/v4 from 4.19.1 to 4.20.1 in /backend ([49fdfb2](https://github.com/BigFlubba/OpenHaven/commit/49fdfb2faea84f897f7b546bee1d8bccfea54e84))
* **deps:** bump github.com/jackc/pgx/v5 from 5.10.0 to 5.13.0 in /backend ([274e465](https://github.com/BigFlubba/OpenHaven/commit/274e465add9c79993a189b951584efa7a5841482))
* **deps:** bump golang.org/x/crypto from 0.55.0 to 0.62.0 in /backend ([2680b8c](https://github.com/BigFlubba/OpenHaven/commit/2680b8cb98683a097dcb8c9246668b92cbf387be))
* **deps:** bump http from 1.6.0 to 1.7.0 in /app ([649de7b](https://github.com/BigFlubba/OpenHaven/commit/649de7b1fcad0aef1a1dfbe981304e7c20396091))
* **deps:** bump image_picker from 1.2.3 to 1.2.4 in /app ([284bdf8](https://github.com/BigFlubba/OpenHaven/commit/284bdf888da98bafd4cff236828c9e9ae6e1c3fb))
* **deps:** bump react-leaflet from 4.2.1 to 5.0.0 in /web ([24cf95b](https://github.com/BigFlubba/OpenHaven/commit/24cf95bf2cd84f5ec099f16485d2eb31225d8d7f))
* **deps:** bump shared_preferences from 2.5.5 to 2.5.6 in /app ([8be2531](https://github.com/BigFlubba/OpenHaven/commit/8be2531817a3e6567e3dac3e0a4aa9e892967d2d))
* **deps:** bump softprops/action-gh-release from 2.6.2 to 3.1.0 ([1def6a9](https://github.com/BigFlubba/OpenHaven/commit/1def6a95c75e349dbae6796d4eb4a7f9c6adc474))
* **deps:** bump unifiedpush from 6.2.0 to 6.2.1 in /app ([661ac9d](https://github.com/BigFlubba/OpenHaven/commit/661ac9d7c94a8c809e931d014c46cdc5483048d2))

## [1.0.2](https://github.com/BigFlubba/OpenHaven/compare/v1.0.1...v1.0.2) (2026-12-27)


### Bug Fixes

* **brand:** use native-alpha emblem, remove logo specks, balance social card ([#34](https://github.com/BigFlubba/OpenHaven/issues/34)) ([5f7539b](https://github.com/BigFlubba/OpenHaven/commit/5f7539b1f9b4a5df7a6cd7ea6d04702ef505a593))


### Chores

* ignore the local Android signing backup dir (.secrets/) ([#32](https://github.com/BigFlubba/OpenHaven/issues/32)) ([3f29949](https://github.com/BigFlubba/OpenHaven/commit/3f29949f68f796390acf11ec81509ccbde9b86a7))

## [1.0.1](https://github.com/BigFlubba/OpenHaven/compare/v1.0.0...v1.0.1) (2026-12-27)


### Continuous Integration

* satisfy SHA-pinning policy for composite actions ([83d7f5b](https://github.com/BigFlubba/OpenHaven/commit/83d7f5bc27f805413c9d9b0708cda43fc4692c9d))


### Chores

* have release-please keep the app version in sync ([ad14841](https://github.com/BigFlubba/OpenHaven/commit/ad148410a77df7ae90f7cf21cd9fc90c1873eeaa))
* **release:** align app version with the 1.0.0 release ([#28](https://github.com/BigFlubba/OpenHaven/issues/28)) ([50e923b](https://github.com/BigFlubba/OpenHaven/commit/50e923b94fe21b0d4cfd942feebabbd3656de8d3))

## 1.0.0 (2026-12-27)


### Features

* **brand:** replace OpenFamily artwork with the OpenHaven identity ([#24](https://github.com/BigFlubba/OpenHaven/issues/24)) ([dd42980](https://github.com/BigFlubba/OpenHaven/commit/dd42980ba9c5bd3eaedc07df5c69e79ebe7575db))


### Bug Fixes

* **ci:** configure release-please packages and bootstrap SHA ([#26](https://github.com/BigFlubba/OpenHaven/issues/26)) ([86bf3c2](https://github.com/BigFlubba/OpenHaven/commit/86bf3c2af1e70fd31940730aba5842bd2e90bf7e))


### Documentation

* **readme:** replace text header with enlarged OpenHaven logo ([#25](https://github.com/BigFlubba/OpenHaven/issues/25)) ([1fa7e06](https://github.com/BigFlubba/OpenHaven/commit/1fa7e065725422e666bfa39fbe60c1009a77ff3a))
* remove upstream website references from README ([#1](https://github.com/BigFlubba/OpenHaven/issues/1)) ([be4f664](https://github.com/BigFlubba/OpenHaven/commit/be4f6642a1eb0674514ce6e4c6a339e761f44c50))


### Continuous Integration

* add release-please, conventional-commit gate, lint/web/docker checks, and branch policy ([#2](https://github.com/BigFlubba/OpenHaven/issues/2)) ([37c3d3d](https://github.com/BigFlubba/OpenHaven/commit/37c3d3d5a640f0ee7e31f3ebf7dbdee36ebd0dd0))
