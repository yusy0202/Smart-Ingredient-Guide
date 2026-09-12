import React, { useState, useEffect, useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Input, Row, Col, Pagination, Spin, Empty, Button, message } from 'antd';
import { SearchOutlined } from '@ant-design/icons';
import { semanticSearch, filterSearch, getCategories, saveSearchHistory } from '../api';
import type { FoodItem, FilterSearchParams } from '../api';
import FoodCard from '../components/FoodCard';
import FilterPanel from '../components/FilterPanel';

const Search: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [keyword, setKeyword] = useState(searchParams.get('q') || '');
  const [foods, setFoods] = useState<FoodItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(12);
  const [categories, setCategories] = useState<string[]>([]);
  const [filters, setFilters] = useState<FilterSearchParams>({});
  const [useSemantic, setUseSemantic] = useState(true);

  useEffect(() => {
    getCategories()
      .then((res: any) => {
        const cats = res.data?.categories || res.categories || res.data || [];
        setCategories(Array.isArray(cats) ? cats.map((c: any) => (typeof c === 'string' ? c : c.name)) : []);
      })
      .catch(() => {});
  }, []);

  const doSearch = useCallback(async () => {
    const q = keyword.trim() || searchParams.get('q') || '';
    if (!q && !filters.category && !filters.exclude_allergens?.length) {
      return;
    }
    setLoading(true);
    try {
      let res: any;
      if (useSemantic && q) {
        res = await semanticSearch({ query: q, top_k: pageSize });
      } else {
        res = await filterSearch({
          keyword: q,
          ...filters,
          page,
          page_size: pageSize,
        });
      }
      setFoods(res.data?.items || res.items || res.data?.data || []);
      setTotal(res.data?.total || res.total || 0);
    } catch {
      message.error('搜索失败，请重试');
    } finally {
      setLoading(false);
    }
  }, [keyword, searchParams, filters, page, pageSize, useSemantic]);

  useEffect(() => {
    const q = searchParams.get('q');
    if (q) {
      setKeyword(q);
    }
  }, [searchParams]);

  useEffect(() => {
    if (keyword || filters.category || filters.exclude_allergens?.length) {
      doSearch();
    }
  }, [page, filters, useSemantic]);

  useEffect(() => {
    const q = searchParams.get('q');
    if (q) {
      setPage(1);
      doSearch();
    }
  }, [searchParams.get('q')]);

  const handleSearch = () => {
    setPage(1);
    setUseSemantic(true);
    setSearchParams({ q: keyword.trim() });
    doSearch();
    // 保存搜索历史
    if (keyword.trim()) {
      saveSearchHistory(keyword.trim()).catch(() => {});
    }
  };

  const handleFilterChange = (newFilters: FilterSearchParams) => {
    setFilters(newFilters);
    setPage(1);
    setUseSemantic(false);
  };

  return (
    <div>
      {/* 搜索栏 */}
      <div style={{ marginBottom: 16 }}>
        <Input.Search
          placeholder="输入食品名称或自然语言描述，如：低卡高蛋白的零食"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          onSearch={handleSearch}
          enterButton={
            <span>
              <SearchOutlined /> 搜索
            </span>
          }
          size="large"
          style={{ maxWidth: '100%' }}
        />
      </div>

      <Row gutter={16}>
        {/* 左侧筛选 */}
        <Col xs={24} md={6}>
          <FilterPanel
            filters={filters}
            onChange={handleFilterChange}
            categories={categories}
          />
          <Button
            block
            type="primary"
            onClick={() => {
              setFilters({});
              setPage(1);
            }}
          >
            重置筛选
          </Button>
        </Col>

        {/* 右侧列表 */}
        <Col xs={24} md={18}>
          <Spin spinning={loading}>
            {foods.length > 0 ? (
              <>
                <Row gutter={[16, 16]}>
                  {foods.map((food) => (
                    <Col xs={24} sm={12} lg={8} key={food.id}>
                      <FoodCard food={food} />
                    </Col>
                  ))}
                </Row>
                <div style={{ textAlign: 'center', marginTop: 24 }}>
                  <Pagination
                    current={page}
                    pageSize={pageSize}
                    total={total}
                    showTotal={(t) => `共 ${t} 条结果`}
                    onChange={(p) => setPage(p)}
                    showSizeChanger={false}
                  />
                </div>
              </>
            ) : (
              <Empty
                description={loading ? '搜索中...' : '暂无搜索结果，试试其他关键词'}
                style={{ padding: 60 }}
              />
            )}
          </Spin>
        </Col>
      </Row>
    </div>
  );
};

export default Search;
