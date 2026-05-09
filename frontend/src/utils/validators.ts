import { RuleObject } from 'antd/es/form';
import { z } from 'zod';

export function zodRule(schema: z.ZodSchema, emptyMessage?: string) {
  return {
    async validator(_: RuleObject, value: unknown) {
      if (value === undefined || value === null || value === '') {
        return Promise.reject(new Error(emptyMessage ?? '请完整填写该项'));
      }

      const result = schema.safeParse(value);
      if (!result.success) {
        return Promise.reject(new Error(result.error.issues[0]?.message ?? '输入格式不正确'));
      }
      return Promise.resolve();
    }
  };
}

export const baseSchemas = {
  name: z.string().min(2, '至少输入 2 个字符').max(100, '内容过长'),
  code: z.string().min(2, '至少输入 2 个字符').max(40, '长度不能超过 40'),
  shortText: z.string().min(2, '至少输入 2 个字符').max(60, '内容过长'),
  longText: z.string().min(2, '至少输入 2 个字符').max(300, '内容过长'),
  track: z.string().min(1, '请输入轨道位置').max(80, '内容过长'),
  password: z.string().min(6, '密码至少 6 位').max(32, '密码长度不能超过 32')
};

