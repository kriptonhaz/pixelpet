(() => {
  const page = __$$hmAppManager$$__.currentApp.current;

  page.module = DeviceRuntimeCore.Page({
    build() {
      let count = 0;

      hmUI.createWidget(hmUI.widget.TEXT, {
        x: 0, y: 70, w: 192, h: 40,
        text: 'Hello World', text_size: 26, color: 0xffffff,
        align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V
      });

      const label = hmUI.createWidget(hmUI.widget.TEXT, {
        x: 0, y: 125, w: 192, h: 110,
        text: '0', text_size: 80, color: 0x4da3ff,
        align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V
      });

      const show = (n) => {
        count = n;
        label.setProperty(hmUI.prop.MORE, { text: String(count) });
      };

      hmUI.createWidget(hmUI.widget.BUTTON, {
        x: 16, y: 255, w: 160, h: 90, radius: 28,
        text: '+1', text_size: 40, color: 0xffffff,
        normal_color: 0x0a6cff, press_color: 0x0847a6,
        click_func: () => show(count + 1)
      });

      hmUI.createWidget(hmUI.widget.BUTTON, {
        x: 36, y: 365, w: 120, h: 56, radius: 20,
        text: 'Reset', text_size: 22, color: 0xffffff,
        normal_color: 0x333333, press_color: 0x555555,
        click_func: () => show(0)
      });
    }
  });
})();
