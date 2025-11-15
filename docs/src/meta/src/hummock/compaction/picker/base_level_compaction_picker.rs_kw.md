# Keywords: base_level_compaction_picker.rs

## File
- **Path:** `src/meta/src/hummock/compaction/picker/base_level_compaction_picker.rs`

## Extracted Keywords

This file contains 148 identified keywords/identifiers.

### Alphabetical Index

#### A

- **`add_pending_task`** - Identifier found in this file
- **`assert_eq`** - Identifier found in this file
#### B

- **`build`** - Identifier found in this file
#### C

- **`CompactionConfig`** - Identifier found in this file
- **`CompactionConfigBuilder`** - Identifier found in this file
- **`CompactionDeveloperConfig`** - Identifier found in this file
- **`CompactionInput`** - Identifier found in this file
- **`CompactionMode`** - Identifier found in this file
- **`CompactionPicker`** - Identifier found in this file
- **`CompactionTaskValidator`** - Identifier found in this file
- **`cfg`** - Identifier found in this file
- **`check_base_level_overlap`** - Identifier found in this file
- **`clone`** - Identifier found in this file
- **`collect_vec`** - Identifier found in this file
- **`compacting_key_range`** - Identifier found in this file
- **`compaction_config`** - Identifier found in this file
- **`compaction_mode`** - Identifier found in this file
- **`compaction_task_validator`** - Identifier found in this file
- **`count`** - Identifier found in this file
- **`create_compaction_picker_for_test`** - Identifier found in this file
- **`create_overlap_strategy`** - Identifier found in this file
#### D

- **`debug_assert`** - Identifier found in this file
- **`default`** - Identifier found in this file
- **`developer_config`** - Identifier found in this file
#### E

- **`enable_check_task_level_overlap`** - Identifier found in this file
- **`enable_optimize_l0_interval_selection`** - Identifier found in this file
- **`enable_trivial_move`** - Identifier found in this file
- **`enumerate`** - Identifier found in this file
#### F

- **`file_size`** - Identifier found in this file
- **`filter`** - Identifier found in this file
- **`flat_map`** - Identifier found in this file
- **`for`** - Identifier found in this file
#### G

- **`generate_l0_nonoverlapping_multi_sublevels`** - Identifier found in this file
- **`generate_l0_nonoverlapping_sublevels`** - Identifier found in this file
- **`generate_l0_overlapping_sublevels`** - Identifier found in this file
- **`generate_level`** - Identifier found in this file
- **`generate_table`** - Identifier found in this file
- **`get_level`** - Identifier found in this file
#### I

- **`InputLevel`** - Identifier found in this file
- **`input_levels`** - Identifier found in this file
- **`into_iter`** - Identifier found in this file
- **`is_empty`** - Identifier found in this file
- **`is_enable`** - Identifier found in this file
- **`is_level_all_pending_compact`** - Identifier found in this file
- **`is_level_pending_compact`** - Identifier found in this file
- **`is_none`** - Identifier found in this file
- **`is_pending_compact`** - Identifier found in this file
- **`iter`** - Identifier found in this file
#### L

- **`LevelCompactionPicker`** - Identifier found in this file
- **`LevelHandler`** - Identifier found in this file
- **`LevelType`** - Identifier found in this file
- **`LocalPickerStatistic`** - Identifier found in this file
- **`len`** - Identifier found in this file
- **`level0_sub_level_compact_level_count`** - Identifier found in this file
- **`level0_tier_compact_file_number`** - Identifier found in this file
- **`level_handler`** - Identifier found in this file
- **`level_handlers`** - Identifier found in this file
- **`level_idx`** - Identifier found in this file
- **`level_type`** - Identifier found in this file
- **`levels_handler`** - Identifier found in this file
- **`local_stats`** - Identifier found in this file
- **`log_counter`** - Identifier found in this file
#### M

- **`map`** - Identifier found in this file
- **`max`** - Identifier found in this file
- **`max_bytes_for_level_base`** - Identifier found in this file
- **`max_bytes_for_level_multiplier`** - Identifier found in this file
- **`max_compaction_bytes`** - Identifier found in this file
- **`max_l0_compact_level_count`** - Identifier found in this file
- **`max_vnode_partition_idx`** - Identifier found in this file
- **`min_compaction_bytes`** - Identifier found in this file
- **`min_overlap_compaction_picker`** - Identifier found in this file
#### N

- **`NonOverlapSubLevelPicker`** - Identifier found in this file
- **`new`** - Identifier found in this file
- **`new_with_validator`** - Identifier found in this file
- **`non_overlap_sub_level_picker`** - Identifier found in this file
#### O

- **`OverlappingLevel`** - Identifier found in this file
- **`overlap_strategy`** - Identifier found in this file
#### P

- **`pending_compact`** - Identifier found in this file
- **`pending_level`** - Identifier found in this file
- **`pending_task_id`** - Identifier found in this file
- **`pending_tasks_ids`** - Identifier found in this file
- **`pick_base_trivial_move`** - Identifier found in this file
- **`pick_compaction`** - Identifier found in this file
- **`pick_l0_multi_non_overlap_level`** - Identifier found in this file
- **`pick_multi_level_to_base`** - Identifier found in this file
- **`pick_trivial_move_task`** - Identifier found in this file
- **`push`** - Identifier found in this file
- **`push_table_level0_nonoverlapping`** - Identifier found in this file
- **`push_table_level0_overlapping`** - Identifier found in this file
- **`push_tables_level0_nonoverlapping`** - Identifier found in this file
#### R

- **`RefCell`** - Identifier found in this file
- **`RisingWave`** - Identifier found in this file
- **`remove_task`** - Identifier found in this file
- **`retain`** - Identifier found in this file
- **`reverse`** - Identifier found in this file
- **`risingwave_common`** - Identifier found in this file
- **`risingwave_hummock_sdk`** - Identifier found in this file
- **`risingwave_pb`** - Identifier found in this file
#### S

- **`Some`** - Identifier found in this file
- **`select_input_size`** - Identifier found in this file
- **`select_level_inputs`** - Identifier found in this file
- **`select_tables`** - Identifier found in this file
- **`selecting_key_range`** - Identifier found in this file
- **`skip_by_overlapping`** - Identifier found in this file
- **`skip_by_pending`** - Identifier found in this file
- **`skip_by_pending_files`** - Identifier found in this file
- **`split_weight_by_vnode`** - Identifier found in this file
- **`sst_allowed_trivial_move_max_count`** - Identifier found in this file
- **`sst_allowed_trivial_move_min_size`** - Identifier found in this file
- **`sst_id`** - Identifier found in this file
- **`sst_size`** - Identifier found in this file
- **`sstable_infos`** - Identifier found in this file
- **`sub_level`** - Identifier found in this file
- **`sub_level_id`** - Identifier found in this file
- **`sub_level_max_compaction_bytes`** - Identifier found in this file
- **`sub_levels`** - Identifier found in this file
#### T

- **`TierCompactionPicker`** - Identifier found in this file
- **`ToBase`** - Identifier found in this file
- **`TrivialMovePicker`** - Identifier found in this file
- **`table_infos`** - Identifier found in this file
- **`target_file_count`** - Identifier found in this file
- **`target_file_size`** - Identifier found in this file
- **`target_input_size`** - Identifier found in this file
- **`target_level`** - Identifier found in this file
- **`target_level_files`** - Identifier found in this file
- **`target_level_size`** - Identifier found in this file
- **`target_level_ssts`** - Identifier found in this file
- **`target_sub_level_id`** - Identifier found in this file
- **`test_compact_l0_to_l1`** - Identifier found in this file
- **`test_l0_to_base_when_all_base_pending`** - Identifier found in this file
- **`test_l0_to_l1_break_on_exceed_compaction_size`** - Identifier found in this file
- **`test_l0_to_l1_break_on_pending_sub_level`** - Identifier found in this file
- **`test_l0_to_l1_compact_conflict`** - Identifier found in this file
- **`test_selecting_key_range_overlap`** - Identifier found in this file
- **`test_skip_compact_write_amplification_limit`** - Identifier found in this file
- **`thread_local`** - Identifier found in this file
- **`tier_task_input`** - Identifier found in this file
- **`total_file_count`** - Identifier found in this file
- **`total_file_size`** - Identifier found in this file
- **`trivial_move`** - Identifier found in this file
- **`trivial_move_picker`** - Identifier found in this file
#### U

- **`uncompressed_file_size`** - Identifier found in this file
- **`unwrap`** - Identifier found in this file
- **`unwrap_or`** - Identifier found in this file
#### V

- **`ValidationRuleType`** - Identifier found in this file
- **`valid_compact_task`** - Identifier found in this file
- **`vnode_partition_count`** - Identifier found in this file
#### W

- **`with_borrow_mut`** - Identifier found in this file

---

*Generated by Repo Book Generator v1.0.0*
