// SPDX-License-Identifier: MIT
#include <errno.h>
#include <zephyr/settings/settings.h>
#include <zeroshift/studio.h>
#include <zmk/physical_layouts.h>

enum layout_mode { USE_IMAGE_DEFAULT = 0, USE_US = 1, USE_JIS = 2 };

ZMK_MATRIX_TRANSFORM_EXTERN(DT_NODELABEL(transform_us));
ZMK_MATRIX_TRANSFORM_EXTERN(DT_NODELABEL(transform_jis));
BUILD_ASSERT(ZEROSHIFT_SLOT_COUNT == 1);

static int layout_index(uint8_t mode) {
    if (mode == USE_IMAGE_DEFAULT) {
        mode = DT_SAME_NODE(DT_CHOSEN(zmk_physical_layout), DT_NODELABEL(layout_us))
                   ? USE_US : USE_JIS;
    }
    if (mode != USE_US && mode != USE_JIS) {
        return -EINVAL;
    }
    zmk_matrix_transform_t transform = mode == USE_US
        ? ZMK_MATRIX_TRANSFORM_T_FOR_NODE(DT_NODELABEL(transform_us))
        : ZMK_MATRIX_TRANSFORM_T_FOR_NODE(DT_NODELABEL(transform_jis));
    struct zmk_physical_layout const *const *layouts;
    size_t count = zmk_physical_layouts_get_list(&layouts);
    for (size_t i = 0; i < count; i++) {
        if (layouts[i]->matrix_transform == transform) {
            return i;
        }
    }
    return -ENOENT;
}

bool zeroshift_mode_supported(size_t slot, uint8_t mode) {
    return slot == 0 && (mode == USE_US || mode == USE_JIS);
}

int zeroshift_start_mode(size_t slot, uint8_t mode) {
    if (slot != 0) {
        return -EINVAL;
    }
    int idx = layout_index(mode);
    if (idx < 0 || idx == zmk_physical_layouts_get_selected()) {
        return idx < 0 ? idx : 0;
    }
    return zmk_physical_layouts_select(idx);
}

/* Studio previews immediately, while a ZeroShift write stages the next boot.
 * A keymap-only Studio save must preserve a pending ZeroShift selection. */
static int studio_baseline = -1;

int __wrap_zmk_physical_layouts_save_selected(void) {
    int selected = zmk_physical_layouts_get_selected();
    if (selected < 0) {
        return selected;
    }
    if (selected == studio_baseline) {
        return 0;
    }
    uint8_t mode;
    if (selected == layout_index(USE_US)) {
        mode = USE_US;
    } else if (selected == layout_index(USE_JIS)) {
        mode = USE_JIS;
    } else {
        return -EINVAL;
    }
    struct zeroshift_state profile;
    int rc = zeroshift_profile(&mode, &profile);
    if (!rc) {
        studio_baseline = selected;
    }
    return rc;
}

int __wrap_zmk_physical_layouts_check_unsaved_selection(void) {
    return studio_baseline < 0 ? -EAGAIN : studio_baseline != zmk_physical_layouts_get_selected();
}

int __wrap_zmk_physical_layouts_revert_selected(void) {
    return studio_baseline < 0 ? -EAGAIN : zmk_physical_layouts_select(studio_baseline);
}

/* A single-layout firmware could persist index 0 irrespective of US/JIS.
 * On first upgrade, use the image default once all legacy settings are loaded. */
static int restore_default_on_first_boot(void) {
    if (studio_baseline >= 0) {
        return 0;
    }
    struct zeroshift_state profile;
    int rc = zeroshift_profile(NULL, &profile);
    if (!rc && !profile.saved[0]) {
        rc = zeroshift_start_mode(0, USE_IMAGE_DEFAULT);
    }
    if (!rc) {
        studio_baseline = zmk_physical_layouts_get_selected();
    }
    return rc;
}
SETTINGS_STATIC_HANDLER_DEFINE_WITH_CPRIO(equinox_layout, "equinox-layout", NULL, NULL,
                                          restore_default_on_first_boot, NULL, 1);

/* The descriptor protocol presents two side selectors. This particular slot is
 * keyboard-wide: both selectors edit the one profile owned by the central. */
const char zeroshift_studio_descriptor[] =
    "{\"model\":\"Equinox\",\"central\":\"left\",\"slots\":["
    "{\"label\":\"物理配列（両側共通・保存後に左手を再起動）\","
    "\"modes\":[[0,\"ファームの初期配列\"],[1,\"US（63キー）\"],[2,\"JIS（64キー）\"]]}]}";

int zeroshift_studio_profile(bool right, const uint8_t *requested, struct zeroshift_state *state) {
    ARG_UNUSED(right);
    int rc = zeroshift_profile(requested, state);
    if (!rc) {
        int selected = zmk_physical_layouts_get_selected();
        if (selected < 0) {
            return selected;
        }
        if (selected != layout_index(state->active[0])) {
            state->active[0] = selected == layout_index(USE_JIS) ? USE_JIS : USE_US;
        }
    }
    return rc;
}
