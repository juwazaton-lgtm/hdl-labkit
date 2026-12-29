# HDL LabKit website · 项目网站

Python 3.10+ builds two static pages in `build/hdl-labkit/` from the checkout.
Only the generated directory is published. No package installation is needed
for building. The deployed site stores a theme preference in local storage
on this origin. It has no analytics, remote scripts, remote fonts or forms.

## Preview · 本地预览

Run from the repository root. 从仓库根目录执行，浏览器打开下方本机地址。

```sh
python site/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory build
```

- English · `http://127.0.0.1:8000/hdl-labkit/`
- 中文 · `http://127.0.0.1:8000/hdl-labkit/zh/`

The hero rescales the first 100 ns of [the measured FSM plot](../docs/media/fsm.svg).
The two cursor labels point to 35 and 55 ns. The lab cards reuse the published
circuit diagrams and waveform SVGs, with the FSM trace in docs/media.
The desktop pictures are [real viewer](../docs/gui/waves.png) and
[editor](../docs/gui/editor.png) captures. Update both language strings in
`build.py` together. Verify release filenames and the Pages base URL before changing versions.

## Browser checks · 浏览器验证

Use Node 22+ and installed Chrome or Edge. Playwright Core is a pinned **test-only**
dependency. Run `npm ci --prefix site --ignore-scripts` and `node site/test.mjs`
after building. Set `CHROME` to the browser executable if it is outside
`/usr/bin/google-chrome`. Set `PREVIEW_DIR` to a folder outside the project to
save optional screenshots. Tests bind to loopback, verify both languages,
navigation, assets, theme persistence, dialogs and six viewport widths.
External links are for manual review and are never opened during CI tests.

## Authorized deployment · 授权部署

1. Review the PR. Pull requests run only the read-only build and browser tests.
   Merging does not deploy. PR 仅构建与测试，合并后不会自动部署。
2. After explicit maintainer approval, choose **Settings → Pages → GitHub Actions**.
   Restrict the **github-pages** environment to main and configure a required reviewer
   where supported. 维护者授权后，选择 GitHub Actions 作为发布来源，限制部署分支并配置审核。
3. In **Actions → Project website → Run workflow**, select **main** and explicitly
   enable **publish**. Verify the reviewed SHA before authorizing. Without this
   input the workflow tests only. Approve the environment review if configured.
   只在确认提交后勾选发布，按环境规则审批。
4. Check the deployment output and test both languages at the intended address
   `https://juwazaton-lgtm.github.io/hdl-labkit/`. Verify screenshots, downloads
   and the eight tutorial links. The site is independent of software releases.
   部署后复查中英文、截图、下载和八个实验入口。网站流程不发布软件版本。
