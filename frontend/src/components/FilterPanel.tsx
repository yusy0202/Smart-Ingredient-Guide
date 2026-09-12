import React from 'react';
import { Card, Slider, Checkbox, Select, Typography, Divider } from 'antd';
import type { FilterSearchParams } from '../api';

const { Title, Text } = Typography;
const { Option } = Select;

interface FilterPanelProps {
  filters: FilterSearchParams;
  onChange: (filters: FilterSearchParams) => void;
  categories: string[];
}

const allergenOptions = [
  { label: '花生', value: '花生' },
  { label: '牛奶', value: '牛奶' },
  { label: '鸡蛋', value: '鸡蛋' },
  { label: '大豆', value: '大豆' },
  { label: '小麦', value: '小麦' },
  { label: '坚果', value: '坚果' },
  { label: '鱼类', value: '鱼类' },
  { label: '甲壳类', value: '甲壳类' },
];

// 营养成分等级划分（基于中国居民膳食营养素参考摄入量）
const nutritionLevels = {
  calories: {
    min: 0, max: 3000,
    marks: {
      0: { label: <Text type="secondary">低</Text>, style: { color: '#52c41a' } },
      1200: { label: <Text strong>正常</Text>, style: { color: '#1890ff' } },
      2200: { label: <Text type="secondary">高</Text>, style: { color: '#f5222d' } },
    },
  },
  protein: {
    min: 0, max: 150,
    marks: {
      0: { label: <Text type="secondary">低</Text>, style: { color: '#52c41a' } },
      40: { label: <Text strong>正常</Text>, style: { color: '#1890ff' } },
      80: { label: <Text type="secondary">高</Text>, style: { color: '#f5222d' } },
    },
  },
  fat: {
    min: 0, max: 150,
    marks: {
      0: { label: <Text type="secondary">低</Text>, style: { color: '#52c41a' } },
      30: { label: <Text strong>正常</Text>, style: { color: '#1890ff' } },
      70: { label: <Text type="secondary">高</Text>, style: { color: '#f5222d' } },
    },
  },
  carbs: {
    min: 0, max: 500,
    marks: {
      0: { label: <Text type="secondary">低</Text>, style: { color: '#52c41a' } },
      100: { label: <Text strong>正常</Text>, style: { color: '#1890ff' } },
      300: { label: <Text type="secondary">高</Text>, style: { color: '#f5222d' } },
    },
  },
};

const FilterPanel: React.FC<FilterPanelProps> = ({ filters, onChange, categories }) => {
  const updateFilter = (key: keyof FilterSearchParams, value: unknown) => {
    onChange({ ...filters, [key]: value });
  };

  const renderSlider = (
    label: string,
    field: 'calories' | 'protein' | 'fat' | 'carbs',
    minField: keyof FilterSearchParams,
    maxField: keyof FilterSearchParams,
  ) => {
    const config = nutritionLevels[field];
    const minValue = (filters[minField] as number) ?? config.min;
    const maxValue = (filters[maxField] as number) ?? config.max;

    return (
      <>
        <Divider orientation="left" plain>{label}</Divider>
        <Slider
          range
          min={config.min}
          max={config.max}
          marks={config.marks}
          step={1}
          value={[minValue, maxValue]}
          onChange={([min, max]) => {
            onChange({ ...filters, [minField]: min, [maxField]: max });
          }}
          trackStyle={[{ backgroundColor: '#1890ff' }]}
          railStyle={{ backgroundColor: '#e8e8e8' }}
        />
      </>
    );
  };

  return (
    <Card style={{ marginBottom: 16 }}>
      <Title level={5}>筛选条件</Title>

      {renderSlider('热量 (kcal)', 'calories', 'calories_min', 'calories_max')}
      {renderSlider('蛋白质 (g)', 'protein', 'protein_min', 'protein_max')}
      {renderSlider('脂肪 (g)', 'fat', 'fat_min', 'fat_max')}
      {renderSlider('碳水化合物 (g)', 'carbs', 'carbs_min', 'carbs_max')}

      <Divider orientation="left" plain>排除过敏原</Divider>
      <Checkbox.Group
        options={allergenOptions}
        value={filters.exclude_allergens || []}
        onChange={(values) => updateFilter('exclude_allergens', values as string[])}
      />

      <Divider orientation="left" plain>分类</Divider>
      <Select
        allowClear
        placeholder="选择分类"
        style={{ width: '100%' }}
        value={filters.category || undefined}
        onChange={(value) => updateFilter('category', value || undefined)}
      >
        {categories.map((cat) => (
          <Option key={cat} value={cat}>
            {cat}
          </Option>
        ))}
      </Select>
    </Card>
  );
};

export default FilterPanel;
