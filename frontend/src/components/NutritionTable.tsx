import React from 'react';
import { Table, Tag } from 'antd';

interface NutritionRow {
  key: string;
  name: string;
  value: number | string;
  unit: string;
  dv?: number;
  level?: 'high' | 'low' | 'normal';
}

interface NutritionTableProps {
  data: {
    calories?: number;
    protein?: number;
    fat?: number;
    carbohydrates?: number;
    fiber?: number;
    sodium?: number;
    sugar?: number;
    cholesterol?: number;
    vitamin_a?: number;
    vitamin_c?: number;
    vitamin_d?: number;
    calcium?: number;
    iron?: number;
    potassium?: number;
  };
}

const nutritionMeta: {
  key: keyof NutritionTableProps['data'];
  name: string;
  unit: string;
  dvHigh?: number;
  dvLow?: number;
}[] = [
  { key: 'calories', name: '热量', unit: 'kcal', dvHigh: 800, dvLow: 100 },
  { key: 'protein', name: '蛋白质', unit: 'g', dvHigh: 50, dvLow: 3 },
  { key: 'fat', name: '脂肪', unit: 'g', dvHigh: 65, dvLow: 3 },
  { key: 'carbohydrates', name: '碳水化合物', unit: 'g', dvHigh: 300, dvLow: 10 },
  { key: 'fiber', name: '膳食纤维', unit: 'g', dvHigh: 30, dvLow: 2 },
  { key: 'sugar', name: '糖', unit: 'g', dvHigh: 50, dvLow: 5 },
  { key: 'sodium', name: '钠', unit: 'mg', dvHigh: 2000, dvLow: 100 },
  { key: 'cholesterol', name: '胆固醇', unit: 'mg', dvHigh: 300, dvLow: 10 },
  { key: 'vitamin_a', name: '维生素A', unit: 'μg', dvHigh: 800, dvLow: 100 },
  { key: 'vitamin_c', name: '维生素C', unit: 'mg', dvHigh: 100, dvLow: 10 },
  { key: 'vitamin_d', name: '维生素D', unit: 'μg', dvHigh: 20, dvLow: 2 },
  { key: 'calcium', name: '钙', unit: 'mg', dvHigh: 1000, dvLow: 100 },
  { key: 'iron', name: '铁', unit: 'mg', dvHigh: 18, dvLow: 2 },
  { key: 'potassium', name: '钾', unit: 'mg', dvHigh: 3500, dvLow: 200 },
];

const NutritionTable: React.FC<NutritionTableProps> = ({ data }) => {
  const rows: NutritionRow[] = nutritionMeta
    .filter((meta) => data[meta.key] !== undefined && data[meta.key] !== null)
    .map((meta) => {
      const val = data[meta.key] as number;
      let level: 'high' | 'low' | 'normal' = 'normal';
      if (meta.dvHigh && val >= meta.dvHigh * 0.8) level = 'high';
      if (meta.dvLow && val <= meta.dvLow) level = 'low';
      return {
        key: meta.key,
        name: meta.name,
        value: val,
        unit: meta.unit,
        level,
      };
    });

  const columns = [
    {
      title: '营养成分',
      dataIndex: 'name',
      key: 'name',
      width: 140,
      render: (text: string, record: NutritionRow) => {
        if (record.level === 'high') return <span style={{ fontWeight: 600, color: '#ff4d4f' }}>{text}</span>;
        if (record.level === 'low') return <span style={{ color: '#52c41a' }}>{text}</span>;
        return text;
      },
    },
    {
      title: '含量',
      dataIndex: 'value',
      key: 'value',
      width: 100,
      render: (val: number | string, record: NutritionRow) => {
        if (record.level === 'high') return <Tag color="red">{val}</Tag>;
        if (record.level === 'low') return <Tag color="green">{val}</Tag>;
        return val;
      },
    },
    {
      title: '单位',
      dataIndex: 'unit',
      key: 'unit',
      width: 80,
    },
    {
      title: '提示',
      key: 'tip',
      render: (_: unknown, record: NutritionRow) => {
        if (record.level === 'high') return <Tag color="volcano">偏高</Tag>;
        if (record.level === 'low') return <Tag color="cyan">偏低</Tag>;
        return <Tag>正常</Tag>;
      },
    },
  ];

  return (
    <Table
      dataSource={rows}
      columns={columns}
      pagination={false}
      size="small"
      bordered
    />
  );
};

export default NutritionTable;
