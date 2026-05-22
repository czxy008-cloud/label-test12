<template>
  <div class="dashboard">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">本月结余</div>
        <div class="stat-value">¥{{ formatMoney(summary.balance) }}</div>
      </div>
      <div class="stat-card income">
        <div class="stat-label">本月收入</div>
        <div class="stat-value">¥{{ formatMoney(summary.income) }}</div>
      </div>
      <div class="stat-card expense">
        <div class="stat-label">本月支出</div>
        <div class="stat-value">¥{{ formatMoney(summary.expense) }}</div>
      </div>
    </div>

    <div class="charts-section">
      <div class="card chart-card">
        <h3 class="chart-title">月度收支趋势</h3>
        <div ref="trendChartRef" class="chart-container"></div>
      </div>
      <div class="card chart-card">
        <h3 class="chart-title">本月支出分类</h3>
        <div ref="categoryChartRef" class="chart-container"></div>
      </div>
    </div>

    <div class="card recent-section">
      <div class="section-header">
        <h3>最近记录</h3>
        <router-link to="/history" class="view-all">查看全部</router-link>
      </div>
      <div v-if="recentTransactions.length === 0" class="empty-state">
        <div class="empty-state-icon">📝</div>
        <p>还没有交易记录</p>
        <router-link to="/add" class="btn btn-primary" style="margin-top: 16px;">添加第一笔记录</router-link>
      </div>
      <div v-else class="transaction-list">
        <div
          v-for="item in recentTransactions"
          :key="item.id"
          class="transaction-item"
        >
          <div class="transaction-icon">{{ item.category.icon }}</div>
          <div class="transaction-info">
            <div class="transaction-category">{{ item.category.name }}</div>
            <div class="transaction-date">{{ item.transaction_date }}</div>
          </div>
          <div class="transaction-note" v-if="item.note">{{ item.note }}</div>
          <div class="transaction-amount" :class="item.type">
            {{ item.type === 'income' ? '+' : '-' }}¥{{ formatMoney(item.amount) }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { transactionApi } from '@/api'

const trendChartRef = ref(null)
const categoryChartRef = ref(null)
let trendChart = null
let categoryChart = null

const summary = ref({ income: 0, expense: 0, balance: 0 })
const recentTransactions = ref([])

function formatMoney(value) {
  return Number(value).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

async function loadSummary() {
  try {
    const { data } = await transactionApi.summary({ period: 'month' })
    summary.value = data
  } catch (e) {
    console.error(e)
  }
}

async function loadRecentTransactions() {
  try {
    const { data } = await transactionApi.list({ page: 1, per_page: 5 })
    recentTransactions.value = data.items
  } catch (e) {
    console.error(e)
  }
}

function initTrendChart() {
  if (!trendChartRef.value) return

  trendChart = echarts.init(trendChartRef.value)

  transactionApi.monthlyTrend({ months: 6 }).then(({ data }) => {
    trendChart.setOption({
      tooltip: {
        trigger: 'axis',
        formatter: '{b}<br/>{a}: ¥{c}'
      },
      legend: {
        data: ['收入', '支出'],
        bottom: 0
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        top: '10%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: data.labels,
        axisLine: { lineStyle: { color: '#ddd' } }
      },
      yAxis: {
        type: 'value',
        axisLabel: {
          formatter: '¥{value}'
        },
        splitLine: { lineStyle: { color: '#eee' } }
      },
      series: [
        {
          name: '收入',
          type: 'line',
          smooth: true,
          data: data.income,
          itemStyle: { color: '#10b981' },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(16, 185, 129, 0.3)' },
              { offset: 1, color: 'rgba(16, 185, 129, 0.05)' }
            ])
          }
        },
        {
          name: '支出',
          type: 'line',
          smooth: true,
          data: data.expense,
          itemStyle: { color: '#ef4444' },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(239, 68, 68, 0.3)' },
              { offset: 1, color: 'rgba(239, 68, 68, 0.05)' }
            ])
          }
        }
      ]
    })
  }).catch(e => console.error(e))
}

function initCategoryChart() {
  if (!categoryChartRef.value) return

  categoryChart = echarts.init(categoryChartRef.value)

  transactionApi.categoryStats({ type: 'expense' }).then(({ data }) => {
    if (data.length === 0) {
      categoryChart.setOption({
        title: {
          text: '暂无支出数据',
          left: 'center',
          top: 'center',
          textStyle: { color: '#999', fontSize: 14 }
        }
      })
      return
    }

    categoryChart.setOption({
      tooltip: {
        trigger: 'item',
        formatter: '{b}: ¥{c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: '5%',
        top: 'center',
        itemWidth: 12,
        itemHeight: 12
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 6,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        data: data.map(item => ({
          name: `${item.icon} ${item.name}`,
          value: item.total
        }))
      }]
    })
  }).catch(e => console.error(e))
}

function handleResize() {
  trendChart?.resize()
  categoryChart?.resize()
}

onMounted(async () => {
  await loadSummary()
  await loadRecentTransactions()
  await nextTick()
  initTrendChart()
  initCategoryChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  categoryChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  color: white;
  border-radius: var(--radius-lg);
  padding: 24px;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-card.income {
  background: linear-gradient(135deg, #10b981, #14b8a6);
}

.stat-card.expense {
  background: linear-gradient(135deg, #ef4444, #f97316);
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
}

.charts-section {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

.chart-card {
  padding: 20px;
}

.chart-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.chart-container {
  height: 300px;
}

.recent-section {
  padding: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-header h3 {
  font-size: 16px;
  font-weight: 600;
}

.view-all {
  color: var(--primary-color);
  font-size: 14px;
}

.view-all:hover {
  text-decoration: underline;
}

.transaction-list {
  border-top: 1px solid var(--border-color);
}

.transaction-item {
  display: flex;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid var(--border-color);
}

.transaction-item:last-child {
  border-bottom: none;
}

.transaction-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: var(--bg-tertiary);
  border-radius: var(--radius-md);
  font-size: 20px;
  margin-right: 16px;
}

.transaction-info {
  flex: 1;
}

.transaction-category {
  font-weight: 500;
  margin-bottom: 2px;
}

.transaction-date {
  font-size: 12px;
  color: var(--text-light);
}

.transaction-note {
  flex: 1;
  color: var(--text-secondary);
  font-size: 14px;
  margin: 0 16px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.transaction-amount {
  font-weight: 600;
  font-size: 16px;
}

.transaction-amount.income {
  color: var(--success-color);
}

.transaction-amount.expense {
  color: var(--danger-color);
}
</style>
