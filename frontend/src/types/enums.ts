export const MigrationStatus = {
  Pending: 'pending',
  InProgress: 'in_progress',
  Completed: 'completed',
  Failed: 'failed',
} as const;
export type MigrationStatus = (typeof MigrationStatus)[keyof typeof MigrationStatus];

export const EntityType = {
  Iteration: 'Iteration',
  Feature: 'Feature',
  UserStory: 'UserStory',
  Defect: 'Defect',
  Task: 'Task',
} as const;
export type EntityType = (typeof EntityType)[keyof typeof EntityType];

export const ItemStatus = {
  Pending: 'pending',
  Success: 'success',
  Failed: 'failed',
  Skipped: 'skipped',
} as const;
export type ItemStatus = (typeof ItemStatus)[keyof typeof ItemStatus];
