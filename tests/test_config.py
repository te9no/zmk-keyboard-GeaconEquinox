from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EquinoxConfigTest(unittest.TestCase):
    def test_shared_trackball_rotation_before_pointer_and_scroll_processing(self):
        left = (ROOT / 'boards/shields/GeaconEquinox/geacon_equinox_left.overlay').read_text()
        axes = '(INPUT_TRANSFORM_XY_SWAP | INPUT_TRANSFORM_X_INVERT | INPUT_TRANSFORM_Y_INVERT)'
        self.assertIn(f'#define EQUINOX_TB_AXES {axes}', left)
        self.assertEqual(left.count('<&zip_xy_transform EQUINOX_TB_AXES>, <&mouse_runtime_input_processor>'), 2)
        self.assertRegex(left, r'EQUINOX_TB_AXES>,\s*<&zip_xy_transform INPUT_TRANSFORM_Y_INVERT>,\s*<&zip_xy_to_scroll_mapper>, <&scroll_runtime_input_processor>')
        for layout in ('us', 'jis'):
            snippet = ROOT / f'snippets/equinox-{layout}/equinox-{layout}.overlay'
            self.assertNotIn('right_tb_listener', snippet.read_text())
        # Convert the former US output back to raw sensor axes and check all directions.
        for observed, expected in [((-1, 0), (0, -1)), ((0, -1), (1, 0)),
                                   ((1, 0), (0, 1)), ((0, 1), (-1, 0))]:
            raw_x, raw_y = -observed[0], observed[1]
            self.assertEqual((-raw_y, -raw_x), expected)

    def test_layouts_have_unique_matrix_positions_and_matching_keymaps(self):
        for layout, count in [('US', 63), ('JIS', 64)]:
            with self.subTest(layout=layout):
                overlay = (ROOT / f'config/physical_{layout.lower()}.dtsi').read_text()
                positions = re.findall(r'RC\((\d+),\s*(\d+)\)', overlay.split('/* Backing slots')[0])
                self.assertEqual(len(positions), count)
                self.assertEqual(len(set(positions)), count)
                self.assertEqual(sum(int(c) < 8 for _, c in positions), 29)
                for row, col in positions:
                    self.assertNotEqual(int(row), int(col) % 8)
                self.assertEqual(overlay.count('&key_physical_attrs'), count)
                keymap = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
                bindings = re.findall(r'bindings\s*=\s*<([^>]+)>', keymap)
                self.assertEqual(len(bindings), 8)
                self.assertTrue(all(b.count('&') == 67 for b in bindings))

    def test_jis_adds_one_position(self):
        def positions(layout):
            text = (ROOT / f'config/physical_{layout}.dtsi').read_text().split('/* Backing slots')[0]
            return set(re.findall(r'RC\((\d+),\s*(\d+)\)', text))
        self.assertEqual(positions('jis') - positions('us'), {('2', '13')})
        self.assertFalse(positions('us') - positions('jis'))

    def test_layout_shift_is_available_in_both_layouts(self):
        for layout in ('US', 'JIS'):
            text = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            self.assertIn('#include "layout_shift.dtsi"', text)
            self.assertIn('compatible = "zmk,behavior-layout-shift-key-press"', text)
            self.assertEqual(text.count('&tog_ls'), 1)

    def test_schematic_scan_pins(self):
        text = (ROOT / 'boards/shields/GeaconEquinox/GeaconEquinox.dtsi').read_text()
        pins = re.findall(r'<&gpio(\d) (\d+) GPIO_ACTIVE_LOW>', text)
        self.assertEqual(pins, [('0', '28'), ('0', '15'), ('0', '19'),
                               ('1', '1'), ('0', '9'), ('0', '10'),
                               ('1', '3'), ('1', '5')])

    def test_led_wiring_and_exclusive_power_owner(self):
        shield = ROOT / 'boards/shields/GeaconEquinox'
        led = (shield / 'GeaconEquinox_led.dtsi').read_text()
        common = (shield / 'GeaconEquinox.dtsi').read_text()
        self.assertIn('#include "GeaconEquinox_led.dtsi"', common)
        self.assertNotIn('led_power_off', common)
        self.assertIn('control-gpios = <&gpio1 13 GPIO_ACTIVE_LOW>', led)
        self.assertEqual(led.count('NRF_PSEL(SPIM_MOSI, 0, 29)'), 2)
        self.assertIn('chain-length = <4>', led)
        self.assertIn('battery-animations = <&empty_animation>', led)
        for side in ('left', 'right'):
            conf = (shield / f'geacon_equinox_{side}.conf').read_text()
            self.assertIn('CONFIG_ZMK_ANIMATION=y', conf)
            self.assertIn('CONFIG_RGBLED_WIDGET=y', conf)

    def test_quiet_cdc(self):
        matrix = (ROOT / 'build.yaml').read_text()
        self.assertNotIn('zmk-usb-logging', matrix)
        self.assertEqual(matrix.count('cdc-touch'), 2)
        conf = (ROOT / 'snippets/equinox-cdc/equinox-cdc.conf').read_text()
        self.assertIn('CONFIG_ZMK_CDC_ACM_BOOTLOADER_TRIGGER=y', conf)
        for side in ('left', 'right'):
            cfg = (ROOT / f'boards/shields/GeaconEquinox/geacon_equinox_{side}.conf').read_text()
            self.assertNotRegex(cfg, r'CONFIG_EQUINOX_.*DIAGNOSTICS=y|LOG_LEVEL_DBG=y')

    def test_pat_reference_driver_and_read_only_diagnostics(self):
        shield = ROOT / 'boards/shields/GeaconEquinox'
        conf = (shield / 'geacon_equinox_left.conf').read_text()
        overlay = (shield / 'geacon_equinox_left.overlay').read_text()
        self.assertIn('CONFIG_ZMK_HIRES_DIAL=y', conf)
        self.assertNotIn('CONFIG_PAT9125=y', conf)
        self.assertNotIn('CONFIG_INPUT_PAT912X=y', conf)
        self.assertIn('compatible = "sekigon,hires-dial"', overlay)
        self.assertIn('pat9125: pat9125@75', overlay)
        self.assertIn('reg = <0x75>', overlay)
        address_hog = re.search(r'pat_address\s*\{([^}]+)', overlay).group(1)
        self.assertIn('input;', address_hog)
        self.assertNotIn('output-low;', address_hog)
        self.assertNotIn('zephyr,deferred-init', overlay)
        diag = (ROOT / 'src/pat_diagnostics.c').read_text()
        self.assertNotIn('device_init(pat)', diag)
        self.assertNotIn('i2c_reg_write', diag)

    def test_fn_enter_dial_button_preserves_base_enter(self):
        for layout in ('US', 'JIS'):
            text = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            base = re.search(r'default_layer\s*\{.*?bindings\s*=\s*<([^>]+)>', text, re.S).group(1)
            fn = re.search(r'function_layer\s*\{.*?bindings\s*=\s*<([^>]+)>', text, re.S).group(1)
            base_bindings = [b.strip() for b in re.findall(r'&\w+[^&]*', base)]
            fn_bindings = [b.strip() for b in re.findall(r'&\w+[^&]*', fn)]
            enter_binding = '&kp ENTER' if layout == 'US' else '&lt 4 ENTER'
            enter_position = base_bindings.index(enter_binding)
            self.assertEqual(fn_bindings[enter_position], '&dial_open')
            self.assertIn('&dial_open', fn_bindings)

    def test_dial_layer_routing_and_tb_isolation(self):
        shield = ROOT / 'boards/shields/GeaconEquinox'
        dial = (ROOT / 'config/equinox_dial.dtsi').read_text()
        self.assertIn('#if defined(EQUINOX_HAS_DIAL)', dial)
        self.assertIn('device = <&hires_dial_scroll>', dial)
        self.assertIn('&{/keymap/function_layer} { sensor-bindings = <&hires_dial_radial_controller 1 1>; };', dial)
        for layer in ('default', 'mouse', 'scroll', 'bt'):
            self.assertIn(f'&{{/keymap/{layer}_layer}} {{ sensor-bindings = <&hires_dial_scroll 10 1>; }};', dial)
        for layout in ('US', 'JIS'):
            keymap = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            self.assertTrue(keymap.rstrip().endswith('#include "equinox_dial.dtsi"'))
        overlay = (shield / 'geacon_equinox_left.overlay').read_text()
        self.assertNotIn('pat_listener', overlay)
        self.assertIn('device = <&right_tb_split>', overlay)
        self.assertLess(overlay.index('pointer {'), overlay.index('scroll {'))
        self.assertIn('layers = <3>;', overlay)
        self.assertIn('layers = <1>;', overlay)
        self.assertNotIn('layers = <1 3>;', overlay)
        scroll = re.search(r'scroll\s*\{([^}]+)', overlay).group(1)
        self.assertIn('INPUT_TRANSFORM_Y_INVERT', scroll)
        self.assertLess(scroll.index('INPUT_TRANSFORM_Y_INVERT'), scroll.index('zip_xy_to_scroll_mapper'))
        self.assertIn('&board_cdc_acm_uart { status = "disabled"; };', overlay)
        self.assertNotIn('&snippet_studio_rpc_usb_uart { status = "disabled";', overlay)
        conf = (shield / 'geacon_equinox_left.conf').read_text()
        self.assertIn('CONFIG_ZMK_HIRES_DIAL_RADIAL_CONTROLLER=y', conf)
        self.assertIn('CONFIG_ZMK_HIRES_DIAL_SCROLL=y', conf)

    def test_dya_subsystems_and_up_pointer_override(self):
        shield = ROOT / 'boards/shields/GeaconEquinox'
        left = (shield / 'geacon_equinox_left.conf').read_text()
        right = (shield / 'geacon_equinox_right.conf').read_text()
        for option in ('RUNTIME_MACRO_STUDIO_RPC', 'RUNTIME_COMBO_STUDIO_RPC',
                       'RUNTIME_INPUT_PROCESSOR_STUDIO_RPC', 'BLE_MANAGEMENT',
                       'BLE_MANAGEMENT_STUDIO_RPC', 'SETTINGS_RPC_STUDIO',
                       'DEVICE_INFO_STUDIO_RPC', 'WATCHDOG_STUDIO_RPC',
                       'KSCAN_DIAGNOSTICS_STUDIO_RPC', 'DEVTOOL_STUDIO_RPC',
                       'PMW3610_STUDIO_RPC'):
            self.assertIn(f'CONFIG_ZMK_{option}=y', left)
        for option in ('PMW3610_SPLIT_RPC_RELAY', 'KSCAN_DIAGNOSTICS', 'WATCHDOG_SPLIT_RELAY'):
            self.assertIn(f'CONFIG_ZMK_{option}=y', right)
        overlay = (shield / 'geacon_equinox_left.overlay').read_text()
        self.assertIn('#include <behaviors/runtime_macro.dtsi>', overlay)
        self.assertIn('&scroll_runtime_input_processor { scale-divisor = <1>; };', overlay)
        for layout in ('US', 'JIS'):
            keymap = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            self.assertIn('&lt 3 UP', keymap)

    def test_input_stream_reports_key_positions_from_central(self):
        shield = ROOT / 'boards/shields/GeaconEquinox'
        left = (shield / 'geacon_equinox_left.conf').read_text()
        right = (shield / 'geacon_equinox_right.conf').read_text()
        for option in ('INPUT_STREAM_FEATURE', 'INPUT_STREAM_FEATURE_STUDIO_RPC'):
            self.assertIn(f'CONFIG_ZMK_{option}=y', left)
            self.assertNotIn(f'CONFIG_ZMK_{option}', right)
        # The module default of 8 drops events on rolls and chords.
        queue = int(re.search(r'^CONFIG_ZMK_INPUT_STREAM_NOTIF_QUEUE_SIZE=(\d+)$', left, re.M).group(1))
        self.assertGreaterEqual(queue, 32)
        west = (ROOT / 'config/west.yml').read_text()
        entry = re.search(r'- name: zmk-feature-input-stream\n\s+remote: cormoran\n\s+revision: ([0-9a-f]{40})\n', west)
        self.assertIsNotNone(entry, 'zmk-feature-input-stream must be pinned to a commit')

    def test_first_fn_thumb_enter_tap_hold(self):
        dial = (ROOT / 'config/equinox_dial.dtsi').read_text()
        self.assertIn('flavor = "tap-preferred";', dial)
        self.assertIn('tapping-term-ms = <200>;', dial)
        self.assertIn('bindings = <&dial_open>, <&kp>;', dial)
        self.assertNotIn('hold-while-undecided', dial)
        for layout in ('US', 'JIS'):
            text = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            base = re.search(r'default_layer\s*\{.*?bindings\s*=\s*<([^>]+)>', text, re.S).group(1)
            fn = re.search(r'function_layer\s*\{.*?bindings\s*=\s*<([^>]+)>', text, re.S).group(1)
            base_bindings = [b.strip() for b in re.findall(r'&\w+[^&]*', base)]
            fn_bindings = [b.strip() for b in re.findall(r'&\w+[^&]*', fn)]
            thumb_space = base_bindings.index('&kp SPACE')
            self.assertEqual(fn_bindings[thumb_space], '&dial_enter 0 ENTER')
            self.assertEqual(fn_bindings[thumb_space + 1:thumb_space + 3], ['&kp ENTER', '&kp ENTER'])
            self.assertEqual(text.count('&dial_enter'), 1)

    def test_dial_mode_survives_fn_release_and_has_exit(self):
        dial = (ROOT / 'config/equinox_dial.dtsi').read_text()
        self.assertIn('#define EQUINOX_DIAL_LAYER 5', dial)
        self.assertIn('&{/keymap/dial_layer} { sensor-bindings = <&hires_dial_radial_controller 1 1>; };', dial)
        opening = re.search(r'dial_open: dial_open\s*\{([^}]+)', dial).group(1)
        self.assertIn('&macro_press &mo EQUINOX_DIAL_LAYER', opening)
        self.assertIn('&macro_pause_for_release', opening)
        self.assertNotIn('&macro_release &mo', opening)
        cancel = re.search(r'dial_cancel: dial_cancel\s*\{([^}]+)', dial).group(1)
        self.assertIn('&macro_release &hires_dial_radial_controller_button', cancel)
        self.assertIn('&macro_release &mo EQUINOX_DIAL_LAYER', cancel)
        for layout in ('US', 'JIS'):
            text = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            self.assertEqual(re.findall(r'^\s*(\w+_layer)\s*\{', text, re.M)[5], 'dial_layer')
            self.assertEqual(text.count('&dial_select 0 0'), 3)
            self.assertEqual(text.count('&dial_cancel'), 2)

    def test_mac_layer_preserves_indices_and_dial_exit(self):
        for layout in ('US', 'JIS'):
            text = (ROOT / f'config/GeaconEquinox_{layout}.keymap').read_text()
            names = re.findall(r'^\s*(\w+_layer)\s*\{', text, re.M)
            self.assertEqual(names, ['default_layer', 'function_layer', 'mouse_layer',
                                    'scroll_layer', 'bt_layer', 'dial_layer',
                                    'mac_layer', 'mac_dial_layer'])
            def keys(layer):
                body = re.search(r'\b' + layer + r'\s*\{.*?bindings\s*=\s*<([^>]+)>',
                                 text, re.S).group(1)
                return [b.strip() for b in re.findall(r'&\w+[^&]*', body.split('/* Alternate-layout')[0])]
            base, fn, mac, guard = [keys(n) for n in
                                   ('default_layer', 'function_layer', 'mac_layer', 'mac_dial_layer')]
            ctrl = base.index('&mt LCTL ESC')
            gui = base.index('&kp LGUI')
            self.assertEqual(mac[ctrl], '&mt LGUI ESC')
            self.assertEqual(mac[gui], '&kp LCTL')
            self.assertTrue(all(k == '&trans' for i, k in enumerate(mac) if i not in (ctrl, gui)))
            self.assertEqual(fn[base.index('&kp T')], '&tog 6')
            self.assertEqual(guard[ctrl], '&dial_cancel')
            self.assertTrue(all(k == '&trans' for i, k in enumerate(guard) if i != ctrl))
            self.assertIn('if-layers = <5 6>;', text)
            self.assertIn('then-layer = <7>;', text)
            self.assertNotIn('sensor-bindings', text)


class InputStackRegression(unittest.TestCase):
    def test_central_system_workqueue_has_studio_headroom(self):
        conf = (ROOT / 'boards/shields/GeaconEquinox/geacon_equinox_left.conf').read_text()
        size = re.search(r'^CONFIG_SYSTEM_WORKQUEUE_STACK_SIZE=(\d+)$', conf, re.M)
        self.assertIsNotNone(size)
        self.assertGreaterEqual(int(size.group(1)), 4096)

    def test_right_input_stack_has_relay_headroom(self):
        conf = (ROOT / 'boards/shields/GeaconEquinox/geacon_equinox_right.conf').read_text()
        size = re.search(r'^CONFIG_INPUT_THREAD_STACK_SIZE=(\d+)$', conf, re.M)
        self.assertIsNotNone(size)
        self.assertGreaterEqual(int(size.group(1)), 4096)


if __name__ == '__main__':
    unittest.main()
